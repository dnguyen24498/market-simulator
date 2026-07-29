import hashlib
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import TeamMembership
from apps.common.enums import (
    CalculationStatus,
    CustomerSegmentCode,
    DatasetStatus,
    DepartmentCode,
    DependencyType,
    ProductAttributeGroupCode,
    SessionRoundStatus,
    SimulationSessionStatus,
    StepType,
    SubmissionStatus,
    TeamRole,
    TeamStatus,
    TeamStepStatus,
    TemplateStatus,
    VisibilityPolicy,
)
from apps.decisions.models import (
    CompanyIdentityDecisionDraft,
    DecisionDraft,
    DecisionSnapshot,
    RoundSubmission,
    TargetSegmentDecisionDraft,
)
from apps.finance.models import InitialCapitalAllocation
from apps.market_data.models import (
    CustomerNeed,
    CustomerNeedPreference,
    CustomerSegment,
    MarketDatasetVersion,
    NeedAttributeMapping,
    Region,
    RegionalMarketPotential,
    SegmentEconomics,
    StoreLocationOption,
)
from apps.products.models import (
    OptionSegmentAffinity,
    ProductAttributeGroup,
    ProductAttributeOption,
    ProductDesignDraft,
    ProductDesignSelection,
)
from apps.rounds.models import (
    RoundDefinition,
    RoundStepDefinition,
    SessionRound,
    StepDependency,
    TeamRound,
    TeamStepProgress,
)
from apps.scoring.models import CalculationRun, FitScoreResult
from apps.simulations.models import (
    CompanyProfile,
    RulesetVersion,
    SimulationSession,
    SimulationTemplate,
    Team,
)

User = get_user_model()

INITIAL_CAPITAL = 500_000_000


class Command(BaseCommand):
    help = 'Seed all Round 1 simulation data'

    def handle(self, *args, **options):
        self.stdout.write('Seeding Round 1 data...')

        admin = self._get_or_create_admin()
        template = self._create_template(admin)
        ruleset = self._create_ruleset(template, admin)
        dataset = self._create_dataset(template, admin)
        segments = self._create_segments(dataset)
        regions = self._create_regions(dataset)
        self._create_regional_potentials(dataset, segments, regions)
        self._create_segment_economics(dataset, segments)
        needs = self._create_customer_needs(dataset)
        self._create_need_preferences(needs, segments)
        self._create_store_locations(dataset, regions)
        attr_groups = self._create_attribute_groups(dataset)
        options = self._create_attribute_options(attr_groups)
        self._create_option_affinities(dataset, options, segments)
        self._create_need_attribute_mappings(needs, attr_groups, options)
        round_def = self._create_round_definition(template)
        step_defs = self._create_step_definitions(round_def)
        self._create_step_dependencies(step_defs)
        session = self._create_session(template, ruleset, dataset, admin)
        teams = self._create_teams(session, admin)
        self._create_company_profiles(teams, segments)
        session_round = self._create_session_round(session, round_def, dataset, ruleset)
        team_rounds = self._create_team_rounds(teams, session_round)
        self._create_team_step_progress(team_rounds, step_defs)
        self._create_initial_capital(teams, session)

        # Financial accounts and initial capital ledger entries for all teams
        from apps.finance.models import FinancialAccount, LedgerTransaction, LedgerEntry

        account_types = ['CASH', 'CAPITAL']
        for team in teams.values():
            for acct_type in account_types:
                FinancialAccount.objects.get_or_create(
                    team=team,
                    account_type=acct_type,
                    defaults={
                        'name': acct_type.replace('_', ' ').title(),
                        'code': f'{acct_type}_{team.display_label.upper().replace(" ", "_")}',
                    },
                )

        for team in teams.values():
            cash_account = FinancialAccount.objects.get(team=team, account_type='CASH')
            capital_account = FinancialAccount.objects.get(team=team, account_type='CAPITAL')
            
            txn = LedgerTransaction.objects.get_or_create(
                team=team,
                transaction_type='INITIAL_CAPITAL',
                source_object_type='Team',
                source_object_id=team.id,
                idempotency_key=f'seed_initial_capital_{team.id}',
                defaults={
                    'description': 'Initial capital allocation - Round 1',
                },
            )[0]
            LedgerEntry.objects.create(
                transaction=txn,
                account=cash_account,
                debit_amount=500_000_000,
                credit_amount=0,
            )
            LedgerEntry.objects.create(
                transaction=txn,
                account=capital_account,
                debit_amount=0,
                credit_amount=500_000_000,
            )

        self.stdout.write(self.style.SUCCESS('Seeded FinancialAccount and LedgerTransaction for all teams'))

        self._create_sample_decisions(team_rounds, step_defs, segments)

        # ProductDesignDraft for Alpha Shoes (submitted team)
        alpha_team_round = team_rounds['Alpha Shoes']
        alpha_design = ProductDesignDraft.objects.create(
            team_round=alpha_team_round,
            name='Alpha Round 1 Design',
            revision=1,
            state='SUBMITTED',
            unit_cost=0,
        )
        # Alpha product selections
        alpha_options = [
            ('MATERIAL', 'MAT_CANVAS'),
            ('SOLE', 'SOL_RUBBER'),
            ('CUSHIONING', 'CUS_GEL'),
            ('COLLAR', 'COL_LOW'),
            ('COLOR', 'CLR_BLACK'),
        ]
        total_cost = 0
        for group_code, option_code in alpha_options:
            group = ProductAttributeGroup.objects.get(dataset_version=dataset, code=group_code)
            option = ProductAttributeOption.objects.get(attribute_group=group, code=option_code)
            total_cost += option.unit_cost
            ProductDesignSelection.objects.create(
                design=alpha_design,
                attribute_group=group,
                selected_option=option,
            )
        alpha_design.unit_cost = total_cost
        alpha_design.save()

        self.stdout.write(self.style.SUCCESS('Seeded ProductDesignDraft for Alpha Shoes'))

        self._create_sample_submissions(team_rounds, segments, dataset, ruleset, step_defs)

        # Audit events
        from apps.audit.models import DomainEvent, AuditLogEntry

        alpha_submission = RoundSubmission.objects.get(team_round=team_rounds['Alpha Shoes'], revision=1)
        calc_run = CalculationRun.objects.get(idempotency_key='alpha-round1-sub1-calc1')

        DomainEvent.objects.create(
            event_type='SESSION_CREATED',
            aggregate_type='SimulationSession',
            aggregate_id=str(session.id),
            actor=admin,
            occurred_at=session.created_at,
            payload={'session_title': session.title, 'join_code': session.join_code},
        )
        DomainEvent.objects.create(
            event_type='ROUND_OPENED',
            aggregate_type='SessionRound',
            aggregate_id=str(session_round.id),
            actor=admin,
            occurred_at=timezone.now(),
            payload={'round': 'Round 1', 'status': 'OPEN'},
        )
        DomainEvent.objects.create(
            event_type='ROUND_SUBMITTED',
            aggregate_type='RoundSubmission',
            aggregate_id=str(alpha_submission.id),
            actor=admin,
            occurred_at=alpha_submission.submitted_at,
            payload={'team': 'Alpha Shoes', 'revision': 1},
        )
        DomainEvent.objects.create(
            event_type='CALCULATION_COMPLETED',
            aggregate_type='CalculationRun',
            aggregate_id=str(calc_run.id),
            actor=admin,
            occurred_at=calc_run.execution_completed_at or timezone.now(),
            payload={'calculator': 'fit_score.v1', 'status': 'SUCCEEDED'},
        )

        AuditLogEntry.objects.create(
            actor=admin,
            action='CREATE_SESSION',
            target_type='SimulationSession',
            target_id=str(session.id),
            after_state={'title': 'Demo Session 2026', 'status': 'RUNNING'},
            ip_address='127.0.0.1',
        )

        self.stdout.write(self.style.SUCCESS('Seeded DomainEvent and AuditLogEntry records'))

        self.stdout.write(self.style.SUCCESS(
            f'\nDone. Seeded:\n'
            f'  Template: {template.name}\n'
            f'  Dataset: {dataset.version} ({3} segments, {3} regions, {5} attr groups, {15} options)\n'
            f'  Session: {session.title} ({len(teams)} teams)\n'
            f'  Round 1: {9} steps, {len(teams)} team-rounds\n'
            f'  Admin: {admin.username} / admin'
        ))

    # ─── helpers ─────────────────────────────────────────────

    def _get_or_create_admin(self):
        user, _ = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@example.com',
                'display_name': 'Facilitator',
                'is_staff': True,
                'is_superuser': True,
            },
        )
        if _:
            user.set_password('admin123')
            user.save()
        return user

    # ─── template & ruleset ──────────────────────────────────

    def _create_template(self, admin):
        obj, _ = SimulationTemplate.objects.get_or_create(
            code='FOOTWEAR_MARKET',
            defaults={
                'name': 'Footwear Market Simulation',
                'description': 'Competitive footwear-market simulation. Teams design products, choose segments, open stores, and compete over 4 rounds.',
                'status': TemplateStatus.PUBLISHED,
                'default_currency': 'VND',
                'default_locale': 'vi-VN',
                'published_at': timezone.now(),
            },
        )
        return obj

    def _create_ruleset(self, template, admin):
        cfg = {
            'initial_capital': INITIAL_CAPITAL,
            'fit_score_formula': 'round1.fit_score.v1',
            'capital_formula': 'round1.capital_commitment.v1',
            'currency': 'VND',
            'min_company_name_length': 2,
            'max_company_name_length': 100,
        }
        checksum = hashlib.sha256(str(cfg).encode()).hexdigest()
        obj, _ = RulesetVersion.objects.get_or_create(
            simulation_template=template,
            version='1.0',
            defaults={
                'status': TemplateStatus.PUBLISHED,
                'configuration': cfg,
                'checksum': checksum,
                'release_notes': 'Initial Round 1 ruleset — Fit Score v1, Capital v1',
                'published_at': timezone.now(),
                'approved_by': admin,
            },
        )
        return obj

    # ─── market dataset ──────────────────────────────────────

    def _create_dataset(self, template, admin):
        checksum = hashlib.sha256(b'round1-market-v1').hexdigest()
        obj, _ = MarketDatasetVersion.objects.get_or_create(
            template=template,
            version='1.0',
            defaults={
                'status': DatasetStatus.PUBLISHED,
                'effective_date': timezone.now().date(),
                'source_filename': 'round1_workbook.xlsx',
                'source_note': 'Derived from Round 1 workbook',
                'checksum': checksum,
                'published_at': timezone.now(),
                'approved_by': admin,
                'created_by': admin,
            },
        )
        return obj

    def _create_segments(self, dataset):
        segs = {}
        data = [
            ('FASHION', 'Fashion', 'Style-conscious consumers who value premium materials and trendy designs.', 1),
            ('SPORT', 'Sport', 'Performance-oriented athletes who prioritize cushioning, durability, and traction.', 2),
            ('BUDGET', 'Budget', 'Price-sensitive buyers looking for affordable, durable, and comfortable footwear.', 3),
        ]
        for code, name, desc, order in data:
            obj, _ = CustomerSegment.objects.get_or_create(
                dataset_version=dataset, code=code,
                defaults={'display_name': name, 'description': desc, 'display_order': order},
            )
            segs[code] = obj
        return segs

    def _create_regions(self, dataset):
        regs = {}
        data = [
            ('HCMC', 'Ho Chi Minh City', 1),
            ('HANOI', 'Hanoi', 2),
            ('HAIPHONG', 'Hai Phong', 3),
        ]
        for code, name, order in data:
            obj, _ = Region.objects.get_or_create(
                dataset_version=dataset, code=code,
                defaults={'display_name': name, 'display_order': order},
            )
            regs[code] = obj
        return regs

    def _create_regional_potentials(self, dataset, segments, regions):
        data = [
            ('HCMC', 'FASHION', 45.0, 5400),
            ('HCMC', 'SPORT', 45.0, 6750),
            ('HCMC', 'BUDGET', 45.0, 9000),
            ('HANOI', 'FASHION', 35.0, 4200),
            ('HANOI', 'SPORT', 35.0, 5250),
            ('HANOI', 'BUDGET', 35.0, 7000),
            ('HAIPHONG', 'FASHION', 20.0, 2400),
            ('HAIPHONG', 'SPORT', 20.0, 3000),
            ('HAIPHONG', 'BUDGET', 20.0, 4000),
        ]
        for r_code, s_code, share, qty in data:
            RegionalMarketPotential.objects.get_or_create(
                dataset_version=dataset,
                region=regions[r_code],
                segment=segments[s_code],
                defaults={'market_share_pct': share, 'customer_quantity': qty},
            )

    def _create_segment_economics(self, dataset, segments):
        data = [
            ('FASHION', 800_000, 350_000, 280_000, 35.0, 9_600_000_000, 1.2, 12000),
            ('SPORT', 650_000, 280_000, 195_000, 30.0, 9_750_000_000, 1.0, 15000),
            ('BUDGET', 350_000, 180_000, 70_000, 20.0, 7_000_000_000, 0.8, 20000),
        ]
        for code, wtp, ref_cost, exp_profit, margin, tar, elasticity, size in data:
            SegmentEconomics.objects.get_or_create(
                dataset_version=dataset, segment=segments[code],
                defaults={
                    'willingness_to_pay': wtp,
                    'reference_production_cost': ref_cost,
                    'expected_profit': exp_profit,
                    'expected_profit_margin': margin,
                    'total_addressable_revenue': tar,
                    'price_elasticity': elasticity,
                    'market_size': size,
                },
            )

    def _create_customer_needs(self, dataset):
        needs = {}
        data = [
            ('NEED_STYLE', 'Stylish Design', 'Thiết kế thời trang', 'Modern and attractive appearance', 1),
            ('NEED_LIGHT', 'Light Weight', 'Trọng lượng nhẹ', 'Easy to wear for long periods', 2),
            ('NEED_CUSHION', 'Cushioning', 'Đệm êm', 'Shock absorption and comfort', 3),
            ('NEED_DURABLE', 'Durability', 'Độ bền', 'Long-lasting materials and construction', 4),
            ('NEED_AFFORD', 'Affordability', 'Giá cả phải chăng', 'Low price point and value for money', 5),
            ('NEED_BREATH', 'Breathability', 'Thoáng khí', 'Air circulation and moisture management', 6),
            ('NEED_PREMIUM', 'Premium Materials', 'Vật liệu cao cấp', 'High-quality leather and finishes', 7),
            ('NEED_COLOR', 'Fashionable Colors', 'Màu sắc thời trang', 'Trendy and vibrant color options', 8),
            ('NEED_TRACTION', 'Traction', 'Độ bám', 'Grip and stability on surfaces', 9),
            ('NEED_VERSATILE', 'Versatility', 'Đa năng', 'Suitable for multiple occasions', 10),
            ('NEED_ANKLE', 'Ankle Support', 'Hỗ trợ mắt cá', 'Stability and injury prevention', 11),
            ('NEED_ECO', 'Eco-Friendly', 'Thân thiện môi trường', 'Sustainable materials and production', 12),
            ('NEED_SLIPON', 'Slip-On Use', 'Dễ mang', 'Easy to put on and take off', 13),
            ('NEED_COMFORT', 'All-Day Comfort', 'Thoải mái cả ngày', 'Comfortable for extended wear', 14),
        ]
        for code, en, vi, desc, order in data:
            obj, _ = CustomerNeed.objects.get_or_create(
                dataset_version=dataset, code=code,
                defaults={
                    'name_en': en,
                    'name_localized': vi,
                    'description': desc,
                    'display_order': order,
                },
            )
            needs[code] = obj
        return needs

    def _create_need_preferences(self, needs, segments):
        data = [
            ('NEED_STYLE', 'FASHION', 9.5, 1, 9.5, True),
            ('NEED_PREMIUM', 'FASHION', 9.0, 2, 9.0, False),
            ('NEED_COLOR', 'FASHION', 8.5, 3, 8.5, False),
            ('NEED_VERSATILE', 'FASHION', 7.5, 4, 7.5, False),
            ('NEED_LIGHT', 'FASHION', 7.0, 5, 7.0, False),
            ('NEED_CUSHION', 'SPORT', 9.5, 1, 9.5, True),
            ('NEED_TRACTION', 'SPORT', 9.0, 2, 9.0, False),
            ('NEED_DURABLE', 'SPORT', 8.5, 3, 8.5, False),
            ('NEED_ANKLE', 'SPORT', 8.0, 4, 8.0, False),
            ('NEED_BREATH', 'SPORT', 7.5, 5, 7.5, False),
            ('NEED_AFFORD', 'BUDGET', 10.0, 1, 10.0, True),
            ('NEED_DURABLE', 'BUDGET', 9.0, 2, 9.0, False),
            ('NEED_COMFORT', 'BUDGET', 8.5, 3, 8.5, False),
            ('NEED_VERSATILE', 'BUDGET', 7.5, 4, 7.5, False),
            ('NEED_ECO', 'BUDGET', 7.0, 5, 7.0, False),
        ]
        for n_code, s_code, score, rank, wavg, is_prim in data:
            CustomerNeedPreference.objects.get_or_create(
                need=needs[n_code],
                segment=segments[s_code],
                defaults={
                    'importance_score': score,
                    'ranking': rank,
                    'weighted_average': wavg,
                    'is_primary': is_prim,
                },
            )

    def _create_store_locations(self, dataset, regions):
        data = [
            ('HCMC', 80_000_000, 12_000_000),
            ('HANOI', 65_000_000, 10_000_000),
            ('HAIPHONG', 40_000_000, 6_000_000),
        ]
        for r_code, open_cost, recur_cost in data:
            StoreLocationOption.objects.get_or_create(
                dataset_version=dataset, region=regions[r_code],
                defaults={
                    'opening_cost': open_cost,
                    'recurring_cost': recur_cost,
                    'active': True,
                },
            )

    # ─── product catalog ─────────────────────────────────────

    def _create_attribute_groups(self, dataset):
        groups = {}
        data = [
            ('MATERIAL', 'Material', 1),
            ('SOLE', 'Sole', 2),
            ('CUSHIONING', 'Cushioning', 3),
            ('COLLAR', 'Collar Type', 4),
            ('COLOR', 'Color', 5),
        ]
        for code, name, order in data:
            obj, _ = ProductAttributeGroup.objects.get_or_create(
                dataset_version=dataset, code=code,
                defaults={'display_name': name, 'display_order': order},
            )
            groups[code] = obj
        return groups

    def _create_attribute_options(self, groups):
        opts = {}
        data = [
            ('MATERIAL', 'MAT_CANVAS', 'Canvas', 'Lightweight fabric upper', 45_000, 1),
            ('MATERIAL', 'MAT_LEATHER', 'Genuine Leather', 'Premium full-grain leather', 80_000, 2),
            ('MATERIAL', 'MAT_SYNTHETIC', 'Synthetic Mesh', 'Durable synthetic material', 35_000, 3),
            ('SOLE', 'SOL_RUBBER', 'Rubber', 'High-traction rubber outsole', 50_000, 1),
            ('SOLE', 'SOL_EVA', 'EVA Foam', 'Lightweight cushioning midsole', 35_000, 2),
            ('SOLE', 'SOL_PU', 'Polyurethane', 'Durable and flexible sole', 40_000, 3),
            ('CUSHIONING', 'CUS_GEL', 'Gel Cushioning', 'Maximum shock absorption technology', 55_000, 1),
            ('CUSHIONING', 'CUS_AIR', 'Air Cushioning', 'Responsive air-pocket cushioning', 60_000, 2),
            ('CUSHIONING', 'CUS_FOAM', 'Memory Foam', 'Comfort-focused memory foam insole', 40_000, 3),
            ('COLLAR', 'COL_LOW', 'Low Cut', 'Maximum freedom of movement', 25_000, 1),
            ('COLLAR', 'COL_MID', 'Mid Cut', 'Balanced support and mobility', 30_000, 2),
            ('COLLAR', 'COL_HIGH', 'High Top', 'Maximum ankle support and stability', 35_000, 3),
            ('COLOR', 'CLR_BLACK', 'Classic Black', 'Timeless versatile black', 15_000, 1),
            ('COLOR', 'CLR_WHITE', 'Pure White', 'Clean minimalist white', 15_000, 2),
            ('COLOR', 'CLR_BOLD', 'Bold Colors', 'Vibrant trend-focused colors', 25_000, 3),
        ]
        for grp_code, code, name, desc, cost, order in data:
            obj, _ = ProductAttributeOption.objects.get_or_create(
                attribute_group=groups[grp_code], code=code,
                defaults={'display_name': name, 'description': desc, 'unit_cost': cost, 'display_order': order},
            )
            opts[code] = obj
        return opts

    def _create_option_affinities(self, dataset, options, segments):
        data = [
            ('MAT_CANVAS', 'FASHION', 0.600), ('MAT_CANVAS', 'SPORT', 0.500), ('MAT_CANVAS', 'BUDGET', 0.800),
            ('MAT_LEATHER', 'FASHION', 0.950), ('MAT_LEATHER', 'SPORT', 0.400), ('MAT_LEATHER', 'BUDGET', 0.150),
            ('MAT_SYNTHETIC', 'FASHION', 0.400), ('MAT_SYNTHETIC', 'SPORT', 0.850), ('MAT_SYNTHETIC', 'BUDGET', 0.700),
            ('SOL_RUBBER', 'FASHION', 0.500), ('SOL_RUBBER', 'SPORT', 0.950), ('SOL_RUBBER', 'BUDGET', 0.700),
            ('SOL_EVA', 'FASHION', 0.700), ('SOL_EVA', 'SPORT', 0.700), ('SOL_EVA', 'BUDGET', 0.850),
            ('SOL_PU', 'FASHION', 0.600), ('SOL_PU', 'SPORT', 0.800), ('SOL_PU', 'BUDGET', 0.750),
            ('CUS_GEL', 'FASHION', 0.650), ('CUS_GEL', 'SPORT', 0.950), ('CUS_GEL', 'BUDGET', 0.550),
            ('CUS_AIR', 'FASHION', 0.750), ('CUS_AIR', 'SPORT', 0.850), ('CUS_AIR', 'BUDGET', 0.400),
            ('CUS_FOAM', 'FASHION', 0.600), ('CUS_FOAM', 'SPORT', 0.500), ('CUS_FOAM', 'BUDGET', 0.900),
            ('COL_LOW', 'FASHION', 0.800), ('COL_LOW', 'SPORT', 0.400), ('COL_LOW', 'BUDGET', 0.600),
            ('COL_MID', 'FASHION', 0.600), ('COL_MID', 'SPORT', 0.750), ('COL_MID', 'BUDGET', 0.650),
            ('COL_HIGH', 'FASHION', 0.400), ('COL_HIGH', 'SPORT', 0.850), ('COL_HIGH', 'BUDGET', 0.500),
            ('CLR_BLACK', 'FASHION', 0.600), ('CLR_BLACK', 'SPORT', 0.750), ('CLR_BLACK', 'BUDGET', 0.850),
            ('CLR_WHITE', 'FASHION', 0.500), ('CLR_WHITE', 'SPORT', 0.700), ('CLR_WHITE', 'BUDGET', 0.800),
            ('CLR_BOLD', 'FASHION', 0.900), ('CLR_BOLD', 'SPORT', 0.350), ('CLR_BOLD', 'BUDGET', 0.400),
        ]
        for opt_code, seg_code, affinity in data:
            OptionSegmentAffinity.objects.get_or_create(
                option=options[opt_code],
                segment=segments[seg_code],
                dataset_version=dataset,
                defaults={'affinity_score': affinity},
            )

    def _create_need_attribute_mappings(self, needs, groups, options):
        mappings = [
            ('NEED_STYLE', 'MATERIAL', 'MAT_LEATHER'),
            ('NEED_STYLE', 'COLOR', 'CLR_BOLD'),
            ('NEED_PREMIUM', 'MATERIAL', 'MAT_LEATHER'),
            ('NEED_COLOR', 'COLOR', 'CLR_BOLD'),
            ('NEED_DURABLE', 'MATERIAL', 'MAT_SYNTHETIC'),
            ('NEED_DURABLE', 'SOLE', 'SOL_RUBBER'),
            ('NEED_LIGHT', 'SOLE', 'SOL_EVA'),
            ('NEED_LIGHT', 'MATERIAL', 'MAT_CANVAS'),
            ('NEED_CUSHION', 'CUSHIONING', 'CUS_GEL'),
            ('NEED_TRACTION', 'SOLE', 'SOL_RUBBER'),
            ('NEED_ANKLE', 'COLLAR', 'COL_HIGH'),
            ('NEED_BREATH', 'MATERIAL', 'MAT_CANVAS'),
            ('NEED_AFFORD', 'MATERIAL', 'MAT_CANVAS'),
            ('NEED_COMFORT', 'CUSHIONING', 'CUS_FOAM'),
        ]
        for n, g, o in mappings:
            NeedAttributeMapping.objects.get_or_create(
                need=needs[n],
                attribute_group=groups[g],
                attribute_option=options[o],
                defaults={'impact_weight': 1.0, 'impact_description': f'{needs[n].name_en} is influenced by {options[o].display_name}.'},
            )

    # ─── round definition ────────────────────────────────────

    def _create_round_definition(self, template):
        obj, _ = RoundDefinition.objects.get_or_create(
            simulation_template=template,
            code='ROUND_1_FOUNDATION',
            defaults={
                'ordinal': 1,
                'title': 'Round 1: Market Entry',
                'description': 'Establish your company, design your product, and choose initial market position.',
                'rule_module_identifier': 'round1',
                'schema_version': '1.0',
            },
        )
        return obj

    def _create_step_definitions(self, round_def):
        steps = {}
        data = [
            ('R1_MARKET_OVERVIEW', 'Market Overview', DepartmentCode.GENERAL, 1, StepType.INFO, True),
            ('R1_COMPANY_IDENTITY', 'Company Identity', DepartmentCode.CEO, 2, StepType.FORM, True),
            ('R1_TARGET_SEGMENT', 'Target Segment', DepartmentCode.MKT, 3, StepType.FORM, True),
            ('R1_CUSTOMER_NEEDS', 'Customer Needs', DepartmentCode.MKT, 4, StepType.INFO, True),
            ('R1_PRODUCT_DESIGN', 'Product Design', DepartmentCode.PROD, 5, StepType.FORM, True),
            ('R1_PRODUCT_EVALUATION', 'Product Evaluation', DepartmentCode.PROD, 6, StepType.REVIEW, True),
            ('R1_SALES_LOCATION', 'Sales Location', DepartmentCode.SALES, 7, StepType.FORM, False),
            ('R1_INITIAL_CAPITAL', 'Initial Capital', DepartmentCode.FIN, 8, StepType.INFO, True),
            ('R1_REVIEW_SUBMIT', 'Review & Submit', DepartmentCode.GENERAL, 9, StepType.CONFIRMATION, True),
        ]
        for code, title, dept, order, stype, required in data:
            obj, _ = RoundStepDefinition.objects.get_or_create(
                round_definition=round_def, code=code,
                defaults={
                    'title': title,
                    'department': dept,
                    'display_order': order,
                    'step_type': stype,
                    'required': required,
                    'enabled': True,
                    'instructions': f'Complete the {title.lower()} step for Round 1.',
                },
            )
            steps[code] = obj
        return steps

    def _create_step_dependencies(self, steps):
        order = [
            'R1_MARKET_OVERVIEW', 'R1_COMPANY_IDENTITY', 'R1_TARGET_SEGMENT',
            'R1_CUSTOMER_NEEDS', 'R1_PRODUCT_DESIGN', 'R1_PRODUCT_EVALUATION',
            'R1_SALES_LOCATION', 'R1_INITIAL_CAPITAL', 'R1_REVIEW_SUBMIT',
        ]
        for i in range(1, len(order)):
            StepDependency.objects.get_or_create(
                predecessor=steps[order[i - 1]],
                successor=steps[order[i]],
                defaults={'dependency_type': DependencyType.MUST_COMPLETE},
            )

    # ─── simulation session ──────────────────────────────────

    def _create_session(self, template, ruleset, dataset, admin):
        obj, _ = SimulationSession.objects.get_or_create(
            join_code='DEMO-2026',
            defaults={
                'simulation_template': template,
                'title': 'Demo Simulation — Q3 2026',
                'facilitator': admin,
                'status': SimulationSessionStatus.RUNNING,
                'starts_at': timezone.now() - timedelta(hours=24),
                'ends_at': timezone.now() + timedelta(days=30),
                'market_dataset_version': dataset,
                'ruleset_version': ruleset,
                'max_teams': 8,
                'max_members_per_team': 5,
            },
        )
        return obj

    def _create_teams(self, session, admin):
        teams = {}
        team_names = ['Alpha Shoes', 'Beta Footwear', 'Gamma Kicks', 'Delta Soles', 'Epsilon Steps']
        for i, name in enumerate(team_names):
            team, _ = Team.objects.get_or_create(
                session=session,
                display_label=name,
                defaults={'status': TeamStatus.ACTIVE},
            )
            if i < 3:
                team.status = TeamStatus.ACTIVE
                team.save()
            teams[name] = team

            user, _ = User.objects.get_or_create(
                username=f'player{i+1}',
                defaults={
                    'email': f'player{i+1}@example.com',
                    'display_name': f'Player {i+1} ({name})',
                },
            )
            if _:
                user.set_password('player123')
                user.save()

            TeamMembership.objects.get_or_create(
                user=user,
                team=team,
                defaults={'role': TeamRole.TEAM_LEAD},
            )
            if i == 0:
                TeamMembership.objects.get_or_create(
                    user=admin, team=team,
                    defaults={'role': TeamRole.TEAM_MEMBER},
                )
        return teams

    def _create_company_profiles(self, teams, segments):
        company_names = {
            'Alpha Shoes': 'Alpha Shoes Co.',
            'Beta Footwear': 'Beta Shoes Ltd.',
            'Gamma Kicks': 'Gamma Shoes Inc.',
            'Delta Soles': 'Delta Footwear JSC',
            'Epsilon Steps': 'Epsilon Kicks Pte.',
        }
        target_segs = ['FASHION', 'SPORT', 'BUDGET', 'FASHION', 'SPORT']
        for i, (team_name, team) in enumerate(teams.items()):
            CompanyProfile.objects.get_or_create(
                team=team,
                defaults={
                    'company_name': company_names.get(team_name, f'{team_name} Co.'),
                    'target_segment': target_segs[i % len(target_segs)],
                },
            )

    def _create_session_round(self, session, round_def, dataset, ruleset):
        obj, _ = SessionRound.objects.get_or_create(
            session=session,
            round_definition=round_def,
            defaults={
                'status': SessionRoundStatus.OPEN,
                'opens_at': timezone.now() - timedelta(hours=2),
                'due_at': timezone.now() + timedelta(days=7),
                'dataset_version_override': dataset,
                'ruleset_version_override': ruleset,
                'submission_policy': {'allow_multiple': False, 'team_lead_only': True},
                'current_revision': 1,
            },
        )
        return obj

    def _create_team_rounds(self, teams, session_round):
        tr_map = {}
        for team_name, team in teams.items():
            obj, _ = TeamRound.objects.get_or_create(
                team=team,
                session_round=session_round,
                defaults={
                    'state': 'IN_PROGRESS',
                    'completion_percentage': 0,
                },
            )
            tr_map[team_name] = obj
        return tr_map

    def _create_team_step_progress(self, team_rounds, step_defs):
        states_map = {
            'Alpha Shoes': ['COMPLETE', 'COMPLETE', 'COMPLETE', 'COMPLETE', 'COMPLETE', 'COMPLETE', 'NOT_STARTED', 'COMPLETE', 'NOT_STARTED'],
            'Beta Footwear': ['COMPLETE', 'COMPLETE', 'COMPLETE', 'COMPLETE', 'IN_PROGRESS', 'NOT_STARTED', 'NOT_STARTED', 'NOT_STARTED', 'NOT_STARTED'],
            'Gamma Kicks': ['COMPLETE', 'COMPLETE', 'COMPLETE', 'NOT_STARTED', 'NOT_STARTED', 'NOT_STARTED', 'NOT_STARTED', 'NOT_STARTED', 'NOT_STARTED'],
            'Delta Soles': ['NOT_STARTED', 'NOT_STARTED', 'NOT_STARTED', 'NOT_STARTED', 'NOT_STARTED', 'NOT_STARTED', 'NOT_STARTED', 'NOT_STARTED', 'NOT_STARTED'],
            'Epsilon Steps': ['COMPLETE', 'IN_PROGRESS', 'NOT_STARTED', 'NOT_STARTED', 'NOT_STARTED', 'NOT_STARTED', 'NOT_STARTED', 'NOT_STARTED', 'NOT_STARTED'],
        }
        steps_ordered = sorted(step_defs.values(), key=lambda s: s.display_order)

        for team_name, tr in team_rounds.items():
            states = states_map.get(team_name, ['NOT_STARTED'] * 9)
            completed = sum(1 for s in states if s == 'COMPLETE')
            tr.completion_percentage = round(completed / 9 * 100, 2)
            tr.save()

            for step_def, state in zip(steps_ordered, states):
                TeamStepProgress.objects.get_or_create(
                    team_round=tr,
                    step_definition=step_def,
                    defaults={
                        'state': state,
                        'completed_at': timezone.now() if state == 'COMPLETE' else None,
                    },
                )

    def _create_initial_capital(self, teams, session):
        for team_name, team in teams.items():
            InitialCapitalAllocation.objects.get_or_create(
                team=team,
                defaults={
                    'opening_capital': INITIAL_CAPITAL,
                    'available_cash': INITIAL_CAPITAL,
                },
            )

    def _create_sample_decisions(self, team_rounds, step_defs, segments):
        # Alpha Shoes has fully configured decisions
        alpha = team_rounds['Alpha Shoes']
        CompanyIdentityDecisionDraft.objects.get_or_create(
            team_round=alpha,
            defaults={
                'proposed_company_name': 'Alpha Shoes Co.',
                'validation_state': 'VALID',
            },
        )
        TargetSegmentDecisionDraft.objects.get_or_create(
            team_round=alpha,
            defaults={
                'selected_segment': 'FASHION',
                'rationale': 'High willingness to pay and brand-building opportunity',
            },
        )

        beta = team_rounds['Beta Footwear']
        CompanyIdentityDecisionDraft.objects.get_or_create(
            team_round=beta,
            defaults={
                'proposed_company_name': 'Beta Shoes Ltd.',
                'validation_state': 'VALID',
            },
        )
        TargetSegmentDecisionDraft.objects.get_or_create(
            team_round=beta,
            defaults={
                'selected_segment': 'SPORT',
                'rationale': 'Largest market size and strong product fit potential',
            },
        )

    def _create_sample_submissions(self, team_rounds, segments, dataset, ruleset, step_defs):
        alpha_tr = team_rounds['Alpha Shoes']
        sub, _ = RoundSubmission.objects.get_or_create(
            team_round=alpha_tr,
            revision=1,
            defaults={
                'status': SubmissionStatus.SUBMITTED,
                'submitted_by': User.objects.get(username='player1'),
                'submitted_at': timezone.now() - timedelta(hours=1),
                'decision_snapshot': {
                    'company_name': 'Alpha Shoes Co.',
                    'target_segment': 'FASHION',
                    'product_options': ['MAT_LEATHER', 'SOL_EVA', 'CUS_GEL', 'COL_LOW', 'CLR_BOLD'],
                },
                'input_checksum': hashlib.sha256(b'alpha-v1').hexdigest(),
                'validation_summary': {'valid': True, 'errors': []},
            },
        )
        alpha_tr.submitted_revision = 1
        alpha_tr.completion_percentage = 100
        alpha_tr.state = 'SUBMITTED'
        alpha_tr.save()

        # Mark all steps complete for Alpha
        for sp in TeamStepProgress.objects.filter(team_round=alpha_tr):
            sp.state = 'COMPLETE'
            sp.completed_at = timezone.now()
            sp.save()

        # Create a calculation run for Alpha
        calc, _ = CalculationRun.objects.get_or_create(
            idempotency_key='alpha-round1-sub1-calc1',
            defaults={
                'submission': sub,
                'calculator_code': 'round1.fit_score.v1',
                'ruleset_version': ruleset,
                'dataset_version': dataset,
                'input_snapshot': sub.decision_snapshot,
                'output_snapshot': {'fashion': 0.820, 'sport': 0.450, 'budget': 0.620},
                'status': CalculationStatus.SUCCEEDED,
                'execution_completed_at': timezone.now() - timedelta(minutes=55),
            },
        )

        # Fit score results
        scores = [
            ('FASHION', 0.820, 0.820, 0.820, True, {'MATERIAL': 0.95, 'SOLE': 0.70, 'CUSHIONING': 0.65, 'COLLAR': 0.80, 'COLOR': 0.90}),
            ('SPORT', 0.450, 0.450, 0.450, False, {'MATERIAL': 0.40, 'SOLE': 0.70, 'CUSHIONING': 0.95, 'COLLAR': 0.40, 'COLOR': 0.35}),
            ('BUDGET', 0.620, 0.620, 0.620, False, {'MATERIAL': 0.15, 'SOLE': 0.85, 'CUSHIONING': 0.55, 'COLLAR': 0.60, 'COLOR': 0.40}),
        ]
        for seg_code, raw, norm, disp, is_tgt, comps in scores:
            FitScoreResult.objects.get_or_create(
                calculation_run=calc,
                segment=segments[seg_code],
                defaults={
                    'raw_score': raw,
                    'normalized_score': norm,
                    'display_score': disp,
                    'component_contributions': comps,
                    'calculator_version': '1.0',
                },
            )
