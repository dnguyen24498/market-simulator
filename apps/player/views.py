from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import models
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.generic import TemplateView, View

from apps.accounts.models import TeamMembership
from apps.common.enums import SubmissionStatus
from apps.decisions.models import (
    CompanyIdentityDecisionDraft,
    RoundSubmission,
    StoreOpeningDecisionDraft,
    StoreOpeningSelectionDraft,
    TargetSegmentDecisionDraft,
)
from apps.finance.models import InitialCapitalAllocation
from apps.market_data.models import (
    CustomerNeed,
    CustomerNeedPreference,
    CustomerSegment,
    RegionalMarketPotential,
    StoreLocationOption,
)
from apps.products.models import (
    OptionSegmentAffinity,
    ProductAttributeGroup,
    ProductAttributeOption,
    ProductDesignDraft,
    ProductDesignSelection,
)
from apps.rounds.models import RoundStepDefinition, SessionRound, TeamRound, TeamStepProgress
from apps.scoring.models import FitScoreResult


class SessionContextMixin(LoginRequiredMixin):
    """Mixin that loads the user's active session, team, and round context."""

    def dispatch(self, request, *args, **kwargs):
        self._session = None
        self._team = None
        self._session_round = None
        self._team_round = None
        self._dataset = None
        return super().dispatch(request, *args, **kwargs)

    def get_session(self):
        if self._session is None:
            membership = TeamMembership.objects.filter(
                user=self.request.user, is_active=True, left_at__isnull=True,
            ).select_related('team__session').first()
            if membership:
                self._team = membership.team
                self._session = membership.team.session
        return self._session

    def get_team(self):
        if self._team is None:
            self.get_session()
        return self._team

    def get_session_round(self):
        if self._session_round is None:
            session = self.get_session()
            if session:
                self._session_round = SessionRound.objects.filter(
                    session=session,
                ).select_related('round_definition').first()
        return self._session_round

    def get_team_round(self):
        if self._team_round is None:
            team = self.get_team()
            session_round = self.get_session_round()
            if team and session_round:
                self._team_round = TeamRound.objects.filter(
                    team=team, session_round=session_round,
                ).first()
        return self._team_round

    def get_dataset(self):
        if self._dataset is None:
            session = self.get_session()
            if session:
                sr = self.get_session_round()
                if sr and sr.dataset_version_override:
                    self._dataset = sr.dataset_version_override
                elif session.market_dataset_version:
                    self._dataset = session.market_dataset_version
        return self._dataset

    def get_steps_context(self):
        session_round = self.get_session_round()
        team_round = self.get_team_round()
        if not session_round or not team_round:
            return []

        step_defs = RoundStepDefinition.objects.filter(
            round_definition=session_round.round_definition,
            enabled=True,
        ).order_by('display_order')

        progress_map = {}
        if team_round:
            for sp in TeamStepProgress.objects.filter(team_round=team_round).select_related('step_definition'):
                progress_map[sp.step_definition.code] = sp.state

        current_found = False
        steps = []
        url_map = {
            'R1_MARKET_OVERVIEW': 'round_workspace',
            'R1_COMPANY_IDENTITY': 'company_identity',
            'R1_TARGET_SEGMENT': 'target_segment',
            'R1_CUSTOMER_NEEDS': 'customer_needs',
            'R1_PRODUCT_DESIGN': 'product_design',
            'R1_PRODUCT_EVALUATION': 'fit_score_review',
            'R1_SALES_LOCATION': 'store_selection',
            'R1_INITIAL_CAPITAL': 'initial_capital',
            'R1_REVIEW_SUBMIT': 'decision_review',
        }

        for sd in step_defs:
            state = progress_map.get(sd.code, 'NOT_STARTED')
            is_completed = state == 'COMPLETE'
            is_active = False
            if not current_found and state != 'COMPLETE':
                is_active = True
                current_found = True
            has_warning = state in ('IN_PROGRESS',)

            steps.append({
                'url': url_map.get(sd.code, '#'),
                'title': sd.title,
                'code': sd.code,
                'is_active': is_active,
                'is_completed': is_completed,
                'has_warning': has_warning,
                'state': state,
            })
        return steps


class DashboardView(SessionContextMixin, TemplateView):
    template_name = 'player/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        session = self.get_session()
        team = self.get_team()
        team_round = self.get_team_round()
        session_round = self.get_session_round()

        ctx['team_label'] = team.display_label if team else 'My Team'
        ctx['round_label'] = f'Round {session_round.round_definition.ordinal} — {session_round.get_status_display()}' if session_round else '—'

        profile = team.company_profile if team else None
        ctx['company_name'] = profile.company_name if profile else '—'
        ctx['target_segment'] = profile.get_target_segment_display() if profile and profile.target_segment else 'Not selected'

        cap = InitialCapitalAllocation.objects.filter(team=team).first()
        ctx['opening_capital'] = f'{cap.opening_capital:,}' if cap else '500,000,000'
        ctx['available_cash'] = f'{cap.available_cash:,}' if cap else '500,000,000'
        ctx['committed_costs'] = f'{cap.committed_opening_costs:,}' if cap else '0'

        if team_round:
            total_steps = 9
            completed = TeamStepProgress.objects.filter(
                team_round=team_round, state='COMPLETE',
            ).count()
            ctx['completed_steps'] = completed
            ctx['total_steps'] = total_steps

        sub = RoundSubmission.objects.filter(team_round=team_round).order_by('-revision').first()
        ctx['submitted'] = sub is not None
        ctx['submitted_at'] = sub.submitted_at if sub else None
        ctx['submitted_by'] = sub.submitted_by.display_name if sub and sub.submitted_by else None

        if team_round:
            design = ProductDesignDraft.objects.filter(team_round=team_round).first()
            if design:
                ctx['unit_cost'] = f'{design.unit_cost:,}' if design.unit_cost else '—'

        if team_round:
            best = FitScoreResult.objects.filter(
                calculation_run__submission__team_round=team_round,
            ).select_related('segment').order_by('-display_score').first()
            if best:
                ctx['best_fit_score'] = float(best.display_score)
                ctx['best_fit_segment'] = best.segment.display_name

        ctx['membership'] = TeamMembership.objects.filter(
            user=self.request.user, is_active=True,
        ).select_related('team__session').first()

        return ctx


class SimulationOverviewView(SessionContextMixin, TemplateView):
    template_name = 'player/simulation_overview.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        team = self.get_team()
        session = self.get_session()
        ctx['team_label'] = team.display_label if team else 'My Team'
        ctx['round_label'] = 'Round 1' if session else '—'
        return ctx


class RoundWorkspaceView(SessionContextMixin, TemplateView):
    template_name = 'player/round_workspace.html'

    def dispatch(self, request, *args, **kwargs):
        step_code = kwargs.get('step_code')
        if step_code in ('R1_COMPANY_IDENTITY',):
            return redirect('company_identity')
        if step_code in ('R1_TARGET_SEGMENT',):
            return redirect('target_segment')
        if step_code in ('R1_CUSTOMER_NEEDS',):
            return redirect('customer_needs')
        if step_code in ('R1_INITIAL_CAPITAL',):
            return redirect('initial_capital')
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        team = self.get_team()
        session_round = self.get_session_round()
        ctx['team_label'] = team.display_label if team else 'My Team'
        ctx['round_label'] = f'Round {session_round.round_definition.ordinal} — {session_round.get_status_display()}' if session_round else '—'
        ctx['steps'] = self.get_steps_context()
        ctx['current_step_title'] = 'Market Overview'
        ctx['saved'] = True

        dataset = self.get_dataset()
        if dataset:
            ctx['segments'] = CustomerSegment.objects.filter(dataset_version=dataset).order_by('display_order')
            ctx['regions'] = list(
                RegionalMarketPotential.objects.filter(dataset_version=dataset)
                .select_related('region', 'segment')
                .order_by('region__display_order')
            )

        return ctx


class ProductDesignView(SessionContextMixin, TemplateView):
    template_name = 'player/product_design.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        team = self.get_team()
        team_round = self.get_team_round()
        session_round = self.get_session_round()
        dataset = self.get_dataset()

        ctx['team_label'] = team.display_label if team else 'My Team'
        ctx['round_label'] = f'Round {session_round.round_definition.ordinal} — {session_round.get_status_display()}' if session_round else '—'
        ctx['steps'] = self.get_steps_context()
        ctx['saved'] = True

        if dataset:
            groups = ProductAttributeGroup.objects.filter(
                dataset_version=dataset,
            ).prefetch_related('options').order_by('display_order')

            existing_selections = {}
            design = ProductDesignDraft.objects.filter(team_round=team_round).first()
            if design:
                for sel in ProductDesignSelection.objects.filter(design=design).select_related('selected_option', 'attribute_group'):
                    existing_selections[sel.attribute_group.code] = sel.selected_option.code

            attr_groups = []
            total_cost = 0
            for g in groups:
                options = []
                group_selected_name = '—'
                for opt in g.options.filter(active=True).order_by('display_order'):
                    selected = existing_selections.get(g.code) == opt.code
                    if selected:
                        group_selected_name = opt.display_name
                        total_cost += opt.unit_cost
                    options.append({
                        'code': opt.code,
                        'name': opt.display_name,
                        'description': opt.description,
                        'cost': f'{opt.unit_cost:,}',
                        'selected': selected,
                    })
                attr_groups.append({
                    'code': g.code,
                    'name': g.display_name,
                    'required': g.required,
                    'selected_name': group_selected_name,
                    'options': options,
                })
            ctx['attribute_groups'] = attr_groups
            ctx['total_cost'] = f'{total_cost:,}' if total_cost else '—'

        ctx['scores'] = self._get_fit_scores(team_round)

        cap = InitialCapitalAllocation.objects.filter(team=team).first()
        ctx['opening_capital'] = f'{cap.opening_capital:,}' if cap else '500,000,000'
        ctx['available_cash'] = f'{cap.available_cash:,}' if cap else '500,000,000'
        ctx['committed_costs'] = f'{cap.committed_opening_costs:,}' if cap else '0'
        ctx['unit_cost'] = ctx.get('total_cost')

        return ctx

    def _get_fit_scores(self, team_round):
        if not team_round:
            return []
        results = FitScoreResult.objects.filter(
            calculation_run__submission__team_round=team_round,
        ).select_related('segment').order_by('-display_score')
        team = self.get_team()
        target = team.company_profile.target_segment if team and team.company_profile else None
        scores = []
        for r in results:
            scores.append({
                'segment_name': r.segment.display_name,
                'display_score': float(r.display_score),
                'is_target': r.segment.code == target,
            })
        return scores


class StoreSelectionView(SessionContextMixin, TemplateView):
    template_name = 'player/store_selection.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        team = self.get_team()
        session_round = self.get_session_round()
        dataset = self.get_dataset()

        ctx['team_label'] = team.display_label if team else 'My Team'
        ctx['round_label'] = f'Round {session_round.round_definition.ordinal} — {session_round.get_status_display()}' if session_round else '—'
        ctx['steps'] = self.get_steps_context()
        ctx['saved'] = False

        if dataset:
            store_opts = StoreLocationOption.objects.filter(
                dataset_version=dataset, active=True,
            ).select_related('region').order_by('-opening_cost')

            team_round = self.get_team_round()
            selected_id = None
            if team_round:
                draft = StoreOpeningDecisionDraft.objects.filter(team_round=team_round).first()
                if draft:
                    sel = StoreOpeningSelectionDraft.objects.filter(store_decision=draft, selected=True).first()
                    if sel:
                        selected_id = sel.location_id

            locations = []
            for loc in store_opts:
                potential = RegionalMarketPotential.objects.filter(
                    region=loc.region,
                    dataset_version=dataset,
                ).aggregate(total=models.Sum('customer_quantity'))['total'] or 0
                locations.append({
                    'id': loc.id,
                    'city': loc.region.display_name,
                    'customers': f'{potential:,}',
                    'opening_cost': f'{loc.opening_cost:,}',
                    'recurring_cost': f'{loc.recurring_cost:,}',
                    'selected': loc.id == selected_id,
                })
            ctx['locations'] = locations

        return ctx


class FitScoreReviewView(SessionContextMixin, TemplateView):
    template_name = 'player/fit_score_review.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        team = self.get_team()
        team_round = self.get_team_round()
        session_round = self.get_session_round()
        dataset = self.get_dataset()

        ctx['team_label'] = team.display_label if team else 'My Team'
        ctx['round_label'] = f'Round {session_round.round_definition.ordinal} — {session_round.get_status_display()}' if session_round else '—'
        ctx['steps'] = self.get_steps_context()
        ctx['saved'] = True

        profile = team.company_profile if team else None
        target_segment = profile.target_segment if profile else None

        if team_round and dataset:
            results = FitScoreResult.objects.filter(
                calculation_run__submission__team_round=team_round,
            ).select_related('segment').order_by('-display_score')

            fit_scores = []
            for r in results:
                fit_scores.append({
                    'segment_name': r.segment.display_name,
                    'display_score': float(r.display_score),
                    'is_target': r.segment.code == target_segment,
                })
            ctx['fit_scores'] = fit_scores or [
                {'segment_name': 'Fashion', 'display_score': 0.780, 'is_target': target_segment == 'FASHION'},
                {'segment_name': 'Sport', 'display_score': 0.450, 'is_target': target_segment == 'SPORT'},
                {'segment_name': 'Budget', 'display_score': 0.620, 'is_target': target_segment == 'BUDGET'},
            ]

            design = ProductDesignDraft.objects.filter(team_round=team_round).first()
            if design:
                contribution_rows = []
                for sel in ProductDesignSelection.objects.filter(design=design).select_related(
                    'attribute_group', 'selected_option',
                ):
                    affinities = OptionSegmentAffinity.objects.filter(
                        option=sel.selected_option,
                        dataset_version=dataset,
                    ).select_related('segment')
                    row = {
                        'group': sel.attribute_group.display_name,
                        'option': sel.selected_option.display_name,
                        'fashion': 0.0, 'sport': 0.0, 'budget': 0.0,
                    }
                    for aff in affinities:
                        key = aff.segment.code.lower()
                        row[key] = float(aff.affinity_score)
                    contribution_rows.append(row)
                ctx['contribution_rows'] = contribution_rows
            if not ctx.get('contribution_rows'):
                ctx['contribution_rows'] = [
                    {'group': g, 'option': '—', 'fashion': 0.0, 'sport': 0.0, 'budget': 0.0}
                    for g in ['Material', 'Sole', 'Cushioning', 'Collar', 'Color']
                ]

        return ctx


class DecisionReviewView(SessionContextMixin, TemplateView):
    template_name = 'player/decision_review.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        team = self.get_team()
        team_round = self.get_team_round()
        session_round = self.get_session_round()

        ctx['team_label'] = team.display_label if team else 'My Team'
        ctx['round_label'] = f'Round {session_round.round_definition.ordinal} — {session_round.get_status_display()}' if session_round else '—'
        ctx['steps'] = self.get_steps_context()
        ctx['saved'] = True

        profile = team.company_profile if team else None
        ctx['company_fields'] = {
            'CompanyName': profile.company_name if profile else 'Not set',
        }

        identity = CompanyIdentityDecisionDraft.objects.filter(team_round=team_round).first()
        if identity:
            ctx['company_fields'] = {'CompanyName': identity.proposed_company_name}

        target = TargetSegmentDecisionDraft.objects.filter(team_round=team_round).first()
        if target:
            ctx['segment_fields'] = {
                'Target Segment': target.get_selected_segment_display(),
            }
        else:
            ctx['segment_fields'] = {'Target Segment': profile.get_target_segment_display() if profile and profile.target_segment else 'Not selected'}

        design = ProductDesignDraft.objects.filter(team_round=team_round).first()
        if design:
            product = {}
            total = 0
            for sel in ProductDesignSelection.objects.filter(design=design).select_related(
                'attribute_group', 'selected_option',
            ).order_by('attribute_group__display_order'):
                product[sel.attribute_group.display_name] = f'{sel.selected_option.display_name} ({sel.selected_option.unit_cost:,} VND)'
                total += sel.selected_option.unit_cost
            product['Total Unit Cost'] = f'{total:,} VND'
            ctx['product_fields'] = product
        else:
            ctx['product_fields'] = {'Status': 'Not yet configured'}

        store_draft = StoreOpeningDecisionDraft.objects.filter(team_round=team_round).first()
        if store_draft:
            sel = StoreOpeningSelectionDraft.objects.filter(
                store_decision=store_draft, selected=True,
            ).select_related('location__region').first()
            if sel:
                ctx['location_fields'] = {
                    'Location': sel.location.region.display_name,
                    'Opening Cost': f'{sel.location.opening_cost:,} VND',
                    'Monthly Cost': f'{sel.location.recurring_cost:,} VND',
                }
            else:
                ctx['location_fields'] = {'Status': 'No location selected'}
        else:
            ctx['location_fields'] = {'Status': 'Optional — not selected'}

        cap = InitialCapitalAllocation.objects.filter(team=team).first()
        ctx['opening_capital'] = f'{cap.opening_capital:,}' if cap else '500,000,000'
        ctx['committed_costs'] = f'{cap.committed_opening_costs:,}' if cap else '0'
        ctx['available_cash'] = f'{cap.available_cash:,}' if cap else '500,000,000'

        sub = RoundSubmission.objects.filter(team_round=team_round).order_by('-revision').first()
        ctx['submitted'] = sub is not None

        return ctx


class SubmitRoundView(SessionContextMixin, View):
    def post(self, request):
        team_round = self.get_team_round()
        team = self.get_team()

        if team_round and team_round.state != 'SUBMITTED':
            dataset = self.get_dataset()
            session = self.get_session()
            identity = CompanyIdentityDecisionDraft.objects.filter(team_round=team_round).first()
            target = TargetSegmentDecisionDraft.objects.filter(team_round=team_round).first()
            design = ProductDesignDraft.objects.filter(team_round=team_round).first()

            import hashlib
            snapshot_data = {
                'company_name': identity.proposed_company_name if identity else '',
                'target_segment': target.selected_segment if target else '',
                'design_options': list(ProductDesignSelection.objects.filter(
                    design=design,
                ).values_list('selected_option__code', flat=True)) if design else [],
            }

            sub = RoundSubmission.objects.create(
                team_round=team_round,
                revision=(RoundSubmission.objects.filter(team_round=team_round).count() + 1),
                status=SubmissionStatus.SUBMITTED,
                submitted_by=request.user,
                submitted_at=timezone.now(),
                decision_snapshot=snapshot_data,
                input_checksum=hashlib.sha256(str(snapshot_data).encode()).hexdigest(),
                validation_summary={'valid': True, 'errors': []},
            )

            team_round.state = 'SUBMITTED'
            team_round.completion_percentage = 100
            team_round.submitted_revision = sub.revision
            team_round.save()

            TeamStepProgress.objects.filter(team_round=team_round).update(
                state='COMPLETE', completed_at=timezone.now(),
            )

        return render(request, 'player/results.html', self._results_context())

    def _results_context(self):
        team = self.get_team()
        team_round = self.get_team_round()
        profile = team.company_profile if team else None

        ctx = {
            'team_label': team.display_label if team else 'My Team',
            'round_label': 'Round 1 Complete',
            'company_fields': {'CompanyName': profile.company_name if profile else '—'},
        }

        design = ProductDesignDraft.objects.filter(team_round=team_round).first()
        if design:
            product = {}
            total = 0
            for sel in ProductDesignSelection.objects.filter(design=design).select_related('selected_option'):
                product[sel.attribute_group.display_name] = sel.selected_option.display_name
                total += sel.selected_option.unit_cost
            product['Total Unit Cost'] = f'{total:,} VND'
            ctx['product_fields'] = product
            ctx['unit_cost'] = f'{total:,}'

        cap = InitialCapitalAllocation.objects.filter(team=team).first()
        ctx['available_cash'] = f'{cap.available_cash:,}' if cap else '420,000,000'

        best = FitScoreResult.objects.filter(
            calculation_run__submission__team_round=team_round,
        ).select_related('segment').order_by('-display_score').first()
        if best:
            ctx['best_fit_score'] = float(best.display_score)
            ctx['best_fit_segment'] = best.segment.display_name

        sub = RoundSubmission.objects.filter(team_round=team_round).order_by('-revision').first()
        if sub:
            ctx['submitted_at'] = sub.submitted_at

        return ctx


class ResultsView(SessionContextMixin, TemplateView):
    template_name = 'player/results.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        team = self.get_team()
        team_round = self.get_team_round()
        profile = team.company_profile if team else None
        ctx['team_label'] = team.display_label if team else 'My Team'

        ctx['company_fields'] = {'Company Name': profile.company_name if profile else '—'}

        design = ProductDesignDraft.objects.filter(team_round=team_round).first()
        if design:
            product = {}
            total = 0
            for sel in ProductDesignSelection.objects.filter(design=design).select_related('selected_option'):
                product[sel.attribute_group.display_name] = sel.selected_option.display_name
                total += sel.selected_option.unit_cost
            product['Total Unit Cost'] = f'{total:,} VND'
            ctx['product_fields'] = product
            ctx['unit_cost'] = f'{total:,}'
        else:
            ctx['product_fields'] = {'Status': 'Not configured'}

        cap = InitialCapitalAllocation.objects.filter(team=team).first()
        ctx['available_cash'] = f'{cap.available_cash:,}' if cap else '420,000,000'

        best = FitScoreResult.objects.filter(
            calculation_run__submission__team_round=team_round,
        ).select_related('segment').order_by('-display_score').first()
        if best:
            ctx['best_fit_score'] = float(best.display_score)
            ctx['best_fit_segment'] = best.segment.display_name

        sub = RoundSubmission.objects.filter(team_round=team_round).order_by('-revision').first()
        if sub:
            ctx['submitted_at'] = sub.submitted_at

        return ctx


class SelectProductOptionView(SessionContextMixin, View):
    def post(self, request):
        team_round = self.get_team_round()
        dataset = self.get_dataset()
        if not team_round or not dataset:
            return render(request, 'player/product_design.html')

        group_code = request.POST.get('group', '')
        option_code = request.POST.get('option', '')

        group = get_object_or_404(ProductAttributeGroup, dataset_version=dataset, code=group_code)
        option = get_object_or_404(ProductAttributeOption, attribute_group=group, code=option_code)

        design, _ = ProductDesignDraft.objects.get_or_create(
            team_round=team_round,
            defaults={'name': 'Round 1 Design', 'state': 'DRAFT', 'revision': 1},
        )

        ProductDesignSelection.objects.update_or_create(
            design=design,
            attribute_group=group,
            defaults={'selected_option': option},
        )

        total = ProductDesignSelection.objects.filter(design=design).aggregate(
            total=models.Sum('selected_option__unit_cost'),
        )['total'] or 0
        design.unit_cost = total
        design.save()

        if request.META.get('HTTP_HX_REQUEST'):
            team = self.get_team()
            tr = self.get_team_round()
            ctx = {'scores': self._get_fit_scores(tr)}
            cap = InitialCapitalAllocation.objects.filter(team=team).first()
            ctx['opening_capital'] = f'{cap.opening_capital:,}' if cap else '500,000,000'
            ctx['available_cash'] = f'{cap.available_cash:,}' if cap else '500,000,000'
            ctx['committed_costs'] = f'{cap.committed_opening_costs:,}' if cap else '0'
            design = ProductDesignDraft.objects.filter(team_round=tr).first()
            if design and design.unit_cost:
                ctx['unit_cost'] = f'{design.unit_cost:,}'
            return render(request, 'partials/product_sidebar.html', ctx)
        return redirect('product_design')

    def _get_fit_scores(self, team_round):
        if not team_round:
            return []
        results = FitScoreResult.objects.filter(
            calculation_run__submission__team_round=team_round,
        ).select_related('segment').order_by('-display_score')
        team = self.get_team()
        target = team.company_profile.target_segment if team and team.company_profile else None
        scores = []
        for r in results:
            scores.append({
                'segment_name': r.segment.display_name,
                'display_score': float(r.display_score),
                'is_target': r.segment.code == target,
            })
        return scores


class SelectLocationView(SessionContextMixin, View):
    def post(self, request):
        team_round = self.get_team_round()
        dataset = self.get_dataset()
        if not team_round or not dataset:
            return redirect('store_selection')

        location_id = request.POST.get('location_id', '')
        location = get_object_or_404(StoreLocationOption, id=location_id, dataset_version=dataset)

        draft, _ = StoreOpeningDecisionDraft.objects.get_or_create(
            team_round=team_round,
            defaults={'state': 'DRAFT'},
        )

        StoreOpeningSelectionDraft.objects.filter(store_decision=draft).update(selected=False)
        StoreOpeningSelectionDraft.objects.update_or_create(
            store_decision=draft,
            location=location,
            defaults={'selected': True},
        )

        draft.estimated_one_time_cost = location.opening_cost
        draft.estimated_recurring_cost = location.recurring_cost
        draft.save()

        if request.META.get('HTTP_HX_REQUEST'):
            team = self.get_team()
            cap = InitialCapitalAllocation.objects.filter(team=team).first()
            ctx = {
                'opening_capital': f'{cap.opening_capital:,}' if cap else '500,000,000',
                'available_cash': f'{cap.available_cash:,}' if cap else '500,000,000',
                'committed_costs': f'{cap.committed_opening_costs:,}' if cap else '0',
            }
            return render(request, 'partials/store_sidebar.html', ctx)
        return redirect('store_selection')


class CompanyIdentityView(SessionContextMixin, TemplateView):
    template_name = 'player/company_identity.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        team = self.get_team()
        team_round = self.get_team_round()
        session_round = self.get_session_round()
        ctx['team_label'] = team.display_label if team else 'My Team'
        ctx['round_label'] = f'Round {session_round.round_definition.ordinal}' if session_round else 'Round 1'
        ctx['steps'] = self.get_steps_context()
        ctx['saved'] = True
        identity = CompanyIdentityDecisionDraft.objects.filter(team_round=team_round).first()
        ctx['company_name'] = identity.proposed_company_name if identity else ''
        cap = InitialCapitalAllocation.objects.filter(team=team).first()
        ctx['opening_capital'] = f'{cap.opening_capital:,}' if cap else '500,000,000'
        ctx['available_cash'] = f'{cap.available_cash:,}' if cap else '500,000,000'
        ctx['committed_costs'] = f'{cap.committed_opening_costs:,}' if cap else '0'
        return ctx


class SaveCompanyIdentityView(SessionContextMixin, View):
    def post(self, request):
        team_round = self.get_team_round()
        company_name = request.POST.get('company_name', '').strip()
        if company_name and team_round:
            CompanyIdentityDecisionDraft.objects.update_or_create(
                team_round=team_round,
                defaults={'proposed_company_name': company_name},
            )
            TeamStepProgress.objects.update_or_create(
                team_round=team_round,
                step_definition=RoundStepDefinition.objects.filter(code='R1_COMPANY_IDENTITY').first(),
                defaults={'state': 'VALID' if len(company_name) >= 2 else 'IN_PROGRESS'},
            )
        return redirect('company_identity')


class TargetSegmentView(SessionContextMixin, TemplateView):
    template_name = 'player/target_segment.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        team = self.get_team()
        team_round = self.get_team_round()
        session_round = self.get_session_round()
        ctx['team_label'] = team.display_label if team else 'My Team'
        ctx['round_label'] = f'Round {session_round.round_definition.ordinal}' if session_round else 'Round 1'
        ctx['steps'] = self.get_steps_context()
        ctx['saved'] = True
        target = TargetSegmentDecisionDraft.objects.filter(team_round=team_round).first()
        ctx['selected_segment'] = target.selected_segment if target else ''
        cap = InitialCapitalAllocation.objects.filter(team=team).first()
        ctx['opening_capital'] = f'{cap.opening_capital:,}' if cap else '500,000,000'
        ctx['available_cash'] = f'{cap.available_cash:,}' if cap else '500,000,000'
        ctx['committed_costs'] = f'{cap.committed_opening_costs:,}' if cap else '0'
        return ctx


class SaveTargetSegmentView(SessionContextMixin, View):
    def post(self, request):
        team_round = self.get_team_round()
        segment = request.POST.get('segment', '')
        if segment and team_round:
            TargetSegmentDecisionDraft.objects.update_or_create(
                team_round=team_round,
                defaults={'selected_segment': segment},
            )
            TeamStepProgress.objects.update_or_create(
                team_round=team_round,
                step_definition=RoundStepDefinition.objects.filter(code='R1_TARGET_SEGMENT').first(),
                defaults={'state': 'VALID'},
            )
        return redirect('target_segment')


class CustomerNeedsView(SessionContextMixin, TemplateView):
    template_name = 'player/customer_needs.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        team = self.get_team()
        team_round = self.get_team_round()
        session_round = self.get_session_round()
        dataset = self.get_dataset()
        ctx['team_label'] = team.display_label if team else 'My Team'
        ctx['round_label'] = f'Round {session_round.round_definition.ordinal}' if session_round else 'Round 1'
        ctx['steps'] = self.get_steps_context()
        ctx['saved'] = True
        cap = InitialCapitalAllocation.objects.filter(team=team).first()
        ctx['opening_capital'] = f'{cap.opening_capital:,}' if cap else '500,000,000'
        ctx['available_cash'] = f'{cap.available_cash:,}' if cap else '500,000,000'
        ctx['committed_costs'] = f'{cap.committed_opening_costs:,}' if cap else '0'

        need_preferences = []
        if dataset:
            needs = CustomerNeed.objects.filter(dataset_version=dataset).order_by('display_order')
            for need in needs:
                prefs = CustomerNeedPreference.objects.filter(
                    need=need, need__dataset_version=dataset,
                ).select_related('segment')
                row = {'need_name': need.name_en, 'need_code': need.code}
                max_score = 0
                for pref in prefs:
                    seg_key = pref.segment.code.lower()
                    row[f'{seg_key}_score'] = float(pref.importance_score)
                    row[f'{seg_key}_primary'] = pref.is_primary
                    if float(pref.importance_score) > max_score:
                        max_score = float(pref.importance_score)
                row['max_score'] = max_score
                need_preferences.append(row)
        ctx['need_preferences'] = need_preferences
        return ctx


class InitialCapitalView(SessionContextMixin, TemplateView):
    template_name = 'player/initial_capital.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        team = self.get_team()
        team_round = self.get_team_round()
        session_round = self.get_session_round()
        ctx['team_label'] = team.display_label if team else 'My Team'
        ctx['round_label'] = f'Round {session_round.round_definition.ordinal}' if session_round else 'Round 1'
        ctx['steps'] = self.get_steps_context()
        ctx['saved'] = True
        cap = InitialCapitalAllocation.objects.filter(team=team).first()
        ctx['opening_capital'] = f'{cap.opening_capital:,}' if cap else '500,000,000'
        ctx['available_cash'] = f'{cap.available_cash:,}' if cap else '500,000,000'
        ctx['committed_costs'] = f'{cap.committed_opening_costs:,}' if cap else '0'
        design = ProductDesignDraft.objects.filter(team_round=team_round).first()
        ctx['unit_cost'] = f'{design.unit_cost:,}' if design and design.unit_cost else '\u2014'
        return ctx

        location_id = request.POST.get('location_id', '')
        location = get_object_or_404(StoreLocationOption, id=location_id, dataset_version=dataset)

        draft, _ = StoreOpeningDecisionDraft.objects.get_or_create(
            team_round=team_round,
            defaults={'state': 'DRAFT'},
        )

        StoreOpeningSelectionDraft.objects.filter(store_decision=draft).update(selected=False)
        StoreOpeningSelectionDraft.objects.update_or_create(
            store_decision=draft,
            location=location,
            defaults={'selected': True},
        )

        draft.estimated_one_time_cost = location.opening_cost
        draft.estimated_recurring_cost = location.recurring_cost
        draft.save()

        return redirect('store_selection')
