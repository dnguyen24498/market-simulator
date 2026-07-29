from django.db import models

from apps.common.enums import (
    DependencyType,
    DepartmentCode,
    SessionRoundStatus,
    StepType,
    TeamStepStatus,
)
from apps.common.models import TimeStampedModel


class RoundDefinition(TimeStampedModel):
    simulation_template = models.ForeignKey(
        'simulations.SimulationTemplate',
        on_delete=models.CASCADE,
        related_name='round_definitions',
    )
    code = models.CharField(max_length=50)
    ordinal = models.PositiveSmallIntegerField()
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    rule_module_identifier = models.CharField(max_length=100)
    schema_version = models.CharField(max_length=20)
    enabled = models.BooleanField(default=True)

    class Meta:
        db_table = 'rounds_definition'
        constraints = [
            models.UniqueConstraint(
                fields=['simulation_template', 'code'],
                name='unique_template_round_code',
            ),
            models.UniqueConstraint(
                fields=['simulation_template', 'ordinal'],
                name='unique_template_round_ordinal',
            ),
        ]

    def __str__(self):
        return f'{self.code} - {self.title}'


class RoundStepDefinition(TimeStampedModel):
    round_definition = models.ForeignKey(
        RoundDefinition,
        on_delete=models.CASCADE,
        related_name='step_definitions',
    )
    code = models.CharField(max_length=50)
    department = models.CharField(
        max_length=20,
        choices=DepartmentCode.choices,
        default=DepartmentCode.GENERAL,
    )
    title = models.CharField(max_length=200)
    instructions = models.TextField(blank=True)
    display_order = models.PositiveSmallIntegerField()
    step_type = models.CharField(
        max_length=20,
        choices=StepType.choices,
        default=StepType.FORM,
    )
    required = models.BooleanField(default=True)
    enabled = models.BooleanField(default=True)
    prerequisite_policy = models.JSONField(default=dict)
    validation_policy = models.JSONField(default=dict)
    ui_component = models.CharField(max_length=100, blank=True)

    class Meta:
        db_table = 'rounds_step_definition'
        constraints = [
            models.UniqueConstraint(
                fields=['round_definition', 'code'],
                name='unique_round_step_code',
            ),
        ]
        ordering = ['display_order']

    def __str__(self):
        return f'{self.code} - {self.title}'


class StepDependency(TimeStampedModel):
    predecessor = models.ForeignKey(
        RoundStepDefinition,
        on_delete=models.CASCADE,
        related_name='successor_dependencies',
    )
    successor = models.ForeignKey(
        RoundStepDefinition,
        on_delete=models.CASCADE,
        related_name='predecessor_dependencies',
    )
    dependency_type = models.CharField(
        max_length=20,
        choices=DependencyType.choices,
        default=DependencyType.MUST_COMPLETE,
    )

    class Meta:
        db_table = 'rounds_step_dependency'
        constraints = [
            models.UniqueConstraint(
                fields=['predecessor', 'successor'],
                name='unique_step_dependency',
            ),
        ]

    def __str__(self):
        return f'{self.predecessor.code} -> {self.successor.code}'


class SessionRound(TimeStampedModel):
    session = models.ForeignKey(
        'simulations.SimulationSession',
        on_delete=models.CASCADE,
        related_name='session_rounds',
    )
    round_definition = models.ForeignKey(
        RoundDefinition,
        on_delete=models.PROTECT,
        related_name='session_rounds',
    )
    status = models.CharField(
        max_length=20,
        choices=SessionRoundStatus.choices,
        default=SessionRoundStatus.SCHEDULED,
    )
    opens_at = models.DateTimeField(null=True, blank=True)
    due_at = models.DateTimeField(null=True, blank=True)
    locked_at = models.DateTimeField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    dataset_version_override = models.ForeignKey(
        'market_data.MarketDatasetVersion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
    )
    ruleset_version_override = models.ForeignKey(
        'simulations.RulesetVersion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
    )
    submission_policy = models.JSONField(default=dict)
    current_revision = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = 'rounds_session_round'
        constraints = [
            models.UniqueConstraint(
                fields=['session', 'round_definition'],
                name='unique_session_round',
            ),
        ]

    def __str__(self):
        return f'{self.session} - {self.round_definition.title}'


class TeamRound(TimeStampedModel):
    team = models.ForeignKey(
        'simulations.Team',
        on_delete=models.CASCADE,
        related_name='team_rounds',
    )
    session_round = models.ForeignKey(
        SessionRound,
        on_delete=models.CASCADE,
        related_name='team_rounds',
    )
    state = models.CharField(max_length=20, default='NOT_STARTED')
    current_step = models.ForeignKey(
        RoundStepDefinition,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
    )
    completion_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
    )
    last_activity_at = models.DateTimeField(auto_now=True)
    submitted_revision = models.PositiveIntegerField(null=True, blank=True)
    result_state = models.CharField(max_length=20, default='PENDING')
    lock_version = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = 'rounds_team_round'
        constraints = [
            models.UniqueConstraint(
                fields=['team', 'session_round'],
                name='unique_team_session_round',
            ),
        ]

    def __str__(self):
        return f'{self.team} - {self.session_round}'


class TeamStepProgress(TimeStampedModel):
    team_round = models.ForeignKey(
        TeamRound,
        on_delete=models.CASCADE,
        related_name='step_progress',
    )
    step_definition = models.ForeignKey(
        RoundStepDefinition,
        on_delete=models.CASCADE,
        related_name='team_progress',
    )
    state = models.CharField(
        max_length=20,
        choices=TeamStepStatus.choices,
        default=TeamStepStatus.NOT_STARTED,
    )
    first_opened_at = models.DateTimeField(null=True, blank=True)
    last_saved_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    validation_summary = models.JSONField(default=dict)

    class Meta:
        db_table = 'rounds_team_step_progress'
        constraints = [
            models.UniqueConstraint(
                fields=['team_round', 'step_definition'],
                name='unique_team_step_progress',
            ),
        ]

    def __str__(self):
        return f'{self.team_round} - {self.step_definition.code}'
