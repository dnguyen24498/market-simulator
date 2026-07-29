from django.conf import settings
from django.db import models

from apps.common.enums import (
    CustomerSegmentCode,
    SimulationSessionStatus,
    TeamStatus,
    TemplateStatus,
)
from apps.common.models import TimeStampedModel


class SimulationTemplate(TimeStampedModel):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    status = models.CharField(
        max_length=20,
        choices=TemplateStatus.choices,
        default=TemplateStatus.DRAFT,
    )
    default_min_team_size = models.PositiveSmallIntegerField(default=2)
    default_max_team_size = models.PositiveSmallIntegerField(default=5)
    default_currency = models.CharField(max_length=3, default='VND')
    default_locale = models.CharField(max_length=10, default='vi-VN')
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'simulations_template'

    def __str__(self):
        return self.name


class RulesetVersion(TimeStampedModel):
    simulation_template = models.ForeignKey(
        SimulationTemplate,
        on_delete=models.CASCADE,
        related_name='ruleset_versions',
    )
    version = models.CharField(max_length=20)
    status = models.CharField(
        max_length=20,
        choices=TemplateStatus.choices,
        default=TemplateStatus.DRAFT,
    )
    configuration = models.JSONField(default=dict)
    checksum = models.CharField(max_length=64)
    release_notes = models.TextField(blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_rulesets',
    )

    class Meta:
        db_table = 'simulations_ruleset_version'
        constraints = [
            models.UniqueConstraint(
                fields=['simulation_template', 'version'],
                name='unique_template_ruleset_version',
            ),
        ]

    def __str__(self):
        return f'{self.simulation_template.code} ruleset {self.version}'


class SimulationSession(TimeStampedModel):
    simulation_template = models.ForeignKey(
        SimulationTemplate,
        on_delete=models.PROTECT,
        related_name='sessions',
    )
    title = models.CharField(max_length=200)
    join_code = models.CharField(max_length=20, unique=True)
    facilitator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='facilitated_sessions',
    )
    status = models.CharField(
        max_length=20,
        choices=SimulationSessionStatus.choices,
        default=SimulationSessionStatus.DRAFT,
    )
    starts_at = models.DateTimeField(null=True, blank=True)
    ends_at = models.DateTimeField(null=True, blank=True)
    market_dataset_version = models.ForeignKey(
        'market_data.MarketDatasetVersion',
        on_delete=models.PROTECT,
        related_name='sessions',
        null=True,
        blank=True,
    )
    ruleset_version = models.ForeignKey(
        RulesetVersion,
        on_delete=models.PROTECT,
        related_name='sessions',
        null=True,
        blank=True,
    )
    max_teams = models.PositiveSmallIntegerField(null=True, blank=True)
    max_members_per_team = models.PositiveSmallIntegerField(null=True, blank=True)
    current_round = models.ForeignKey(
        'rounds.SessionRound',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
    )

    class Meta:
        db_table = 'simulations_session'

    def __str__(self):
        return self.title


class SessionStaffAssignment(TimeStampedModel):
    session = models.ForeignKey(
        SimulationSession,
        on_delete=models.CASCADE,
        related_name='staff_assignments',
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='session_staff_assignments',
    )
    role = models.CharField(max_length=20)
    permissions_override = models.JSONField(default=dict)
    active_from = models.DateTimeField(auto_now_add=True)
    active_until = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'simulations_staff_assignment'
        constraints = [
            models.UniqueConstraint(
                fields=['session', 'user'],
                name='unique_session_staff',
            ),
        ]

    def __str__(self):
        return f'{self.user} in {self.session} ({self.role})'


class Team(TimeStampedModel):
    session = models.ForeignKey(
        SimulationSession,
        on_delete=models.CASCADE,
        related_name='teams',
    )
    display_label = models.CharField(max_length=100)
    status = models.CharField(
        max_length=20,
        choices=TeamStatus.choices,
        default=TeamStatus.FORMING,
    )

    class Meta:
        db_table = 'simulations_team'

    def __str__(self):
        return f'{self.display_label} ({self.session})'


class CompanyProfile(TimeStampedModel):
    team = models.OneToOneField(
        Team,
        on_delete=models.CASCADE,
        related_name='company_profile',
    )
    company_name = models.CharField(max_length=200)
    target_segment = models.CharField(
        max_length=20,
        choices=CustomerSegmentCode.choices,
        null=True,
        blank=True,
    )
    effective_submission = models.ForeignKey(
        'decisions.RoundSubmission',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
    )
    effective_round = models.ForeignKey(
        'rounds.SessionRound',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
    )
    effective_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'simulations_company_profile'

    def __str__(self):
        return self.company_name
