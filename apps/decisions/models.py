from django.conf import settings
from django.db import models

from apps.common.enums import CustomerSegmentCode, SubmissionStatus
from apps.common.models import TimeStampedModel


class DecisionDraft(TimeStampedModel):
    team_round = models.ForeignKey(
        'rounds.TeamRound',
        on_delete=models.CASCADE,
        related_name='decision_drafts',
    )
    step_definition = models.ForeignKey(
        'rounds.RoundStepDefinition',
        on_delete=models.CASCADE,
        related_name='decision_drafts',
    )
    payload = models.JSONField(default=dict)
    payload_schema_version = models.CharField(max_length=20)
    validation_state = models.CharField(max_length=20, default='DRAFT')
    validation_errors = models.JSONField(default=list)
    revision = models.PositiveIntegerField(default=1)
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='updated_decisions',
    )
    lock_version = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = 'decisions_draft'
        constraints = [
            models.UniqueConstraint(
                fields=['team_round', 'step_definition'],
                name='unique_draft_per_team_round_step',
            ),
        ]

    def __str__(self):
        return f'{self.team_round} - {self.step_definition.code}'


class DecisionValidationResult(TimeStampedModel):
    draft = models.ForeignKey(
        DecisionDraft,
        on_delete=models.CASCADE,
        related_name='validation_results',
    )
    valid = models.BooleanField(default=True)
    error_code = models.CharField(max_length=50, blank=True)
    field_path = models.CharField(max_length=200, blank=True)
    message = models.TextField(blank=True)
    severity = models.CharField(max_length=20, default='ERROR')
    evaluated_rule = models.CharField(max_length=100, blank=True)

    class Meta:
        db_table = 'decisions_validation_result'

    def __str__(self):
        return f'Validation: {"PASS" if self.valid else self.error_code}'


class RoundSubmission(TimeStampedModel):
    team_round = models.ForeignKey(
        'rounds.TeamRound',
        on_delete=models.CASCADE,
        related_name='submissions',
    )
    revision = models.PositiveIntegerField()
    status = models.CharField(
        max_length=30,
        choices=SubmissionStatus.choices,
        default=SubmissionStatus.SUBMITTED,
    )
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='submitted_rounds',
    )
    submitted_at = models.DateTimeField(auto_now_add=True)
    decision_snapshot = models.JSONField(default=dict)
    input_checksum = models.CharField(max_length=64)
    validation_summary = models.JSONField(default=dict)
    previous_revision = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='superseding_submissions',
    )

    class Meta:
        db_table = 'decisions_submission'
        constraints = [
            models.UniqueConstraint(
                fields=['team_round', 'revision'],
                name='unique_submission_revision',
            ),
        ]

    def __str__(self):
        return f'{self.team_round} submission r{self.revision}'


class DecisionSnapshot(TimeStampedModel):
    submission = models.ForeignKey(
        RoundSubmission,
        on_delete=models.CASCADE,
        related_name='decision_snapshots',
    )
    step_code = models.CharField(max_length=50)
    schema_version = models.CharField(max_length=20)
    snapshot_type = models.CharField(max_length=100)
    snapshot_identifier = models.CharField(max_length=200)
    payload = models.JSONField(default=dict)
    payload_checksum = models.CharField(max_length=64)

    class Meta:
        db_table = 'decisions_snapshot'
        constraints = [
            models.UniqueConstraint(
                fields=['submission', 'step_code'],
                name='unique_snapshot_per_step',
            ),
        ]

    def __str__(self):
        return f'{self.submission} - {self.step_code}'


class CompanyIdentityDecisionDraft(TimeStampedModel):
    team_round = models.OneToOneField(
        'rounds.TeamRound',
        on_delete=models.CASCADE,
        related_name='company_identity_draft',
    )
    proposed_company_name = models.CharField(max_length=200)
    validation_state = models.CharField(max_length=20, default='DRAFT')

    class Meta:
        db_table = 'decisions_company_identity'

    def __str__(self):
        return self.proposed_company_name


class TargetSegmentDecisionDraft(TimeStampedModel):
    team_round = models.OneToOneField(
        'rounds.TeamRound',
        on_delete=models.CASCADE,
        related_name='target_segment_draft',
    )
    selected_segment = models.CharField(
        max_length=20,
        choices=CustomerSegmentCode.choices,
    )
    rationale = models.TextField(blank=True)

    class Meta:
        db_table = 'decisions_target_segment'

    def __str__(self):
        return f'{self.team_round} → {self.selected_segment}'


class StoreOpeningDecisionDraft(TimeStampedModel):
    team_round = models.OneToOneField(
        'rounds.TeamRound',
        on_delete=models.CASCADE,
        related_name='store_opening_draft',
    )
    state = models.CharField(max_length=20, default='DRAFT')
    estimated_one_time_cost = models.PositiveBigIntegerField(null=True, blank=True)
    estimated_recurring_cost = models.PositiveBigIntegerField(null=True, blank=True)

    class Meta:
        db_table = 'decisions_store_opening'

    def __str__(self):
        return f'Store opening for {self.team_round}'


class StoreOpeningSelectionDraft(TimeStampedModel):
    store_decision = models.ForeignKey(
        StoreOpeningDecisionDraft,
        on_delete=models.CASCADE,
        related_name='selections',
    )
    location = models.ForeignKey(
        'market_data.StoreLocationOption',
        on_delete=models.PROTECT,
        related_name='store_selections',
    )
    selected = models.BooleanField(default=True)

    class Meta:
        db_table = 'decisions_store_selection'
        constraints = [
            models.UniqueConstraint(
                fields=['store_decision', 'location'],
                name='unique_store_selection',
            ),
        ]

    def __str__(self):
        return f'{self.location} - {"Selected" if self.selected else "Not selected"}'


class Store(TimeStampedModel):
    team = models.ForeignKey(
        'simulations.Team',
        on_delete=models.CASCADE,
        related_name='stores',
    )
    region = models.ForeignKey(
        'market_data.Region',
        on_delete=models.PROTECT,
        related_name='team_stores',
    )
    source_location_option = models.ForeignKey(
        'market_data.StoreLocationOption',
        on_delete=models.PROTECT,
        related_name='created_stores',
    )
    opened_in_round = models.ForeignKey(
        'rounds.SessionRound',
        on_delete=models.PROTECT,
        related_name='stores_opened',
    )
    status = models.CharField(max_length=20, default='PLANNED')
    opening_cost = models.PositiveBigIntegerField()
    recurring_cost = models.PositiveBigIntegerField()
    capacity_modifier = models.DecimalField(max_digits=5, decimal_places=2, default=1.0)

    class Meta:
        db_table = 'decisions_store'

    def __str__(self):
        return f'{self.team} store at {self.region}'
