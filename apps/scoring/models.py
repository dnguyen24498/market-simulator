from django.db import models

from apps.common.enums import CalculationStatus, VisibilityPolicy
from apps.common.models import TimeStampedModel


class CalculationRun(TimeStampedModel):
    submission = models.ForeignKey(
        'decisions.RoundSubmission',
        on_delete=models.CASCADE,
        related_name='calculation_runs',
        null=True,
        blank=True,
    )
    session_round = models.ForeignKey(
        'rounds.SessionRound',
        on_delete=models.CASCADE,
        related_name='calculation_runs',
        null=True,
        blank=True,
    )
    calculator_code = models.CharField(max_length=100)
    ruleset_version = models.ForeignKey(
        'simulations.RulesetVersion',
        on_delete=models.PROTECT,
        related_name='calculation_runs',
    )
    dataset_version = models.ForeignKey(
        'market_data.MarketDatasetVersion',
        on_delete=models.PROTECT,
        related_name='calculation_runs',
    )
    input_snapshot = models.JSONField(default=dict)
    output_snapshot = models.JSONField(default=dict)
    trace = models.JSONField(default=dict)
    status = models.CharField(
        max_length=20,
        choices=CalculationStatus.choices,
        default=CalculationStatus.PENDING,
    )
    execution_started_at = models.DateTimeField(null=True, blank=True)
    execution_completed_at = models.DateTimeField(null=True, blank=True)
    error_details = models.JSONField(default=dict)
    idempotency_key = models.CharField(max_length=200, unique=True)

    class Meta:
        db_table = 'scoring_calculation_run'

    def __str__(self):
        return f'{self.calculator_code} run for {self.submission or self.session_round}'


class SimulationResult(TimeStampedModel):
    calculation_run = models.ForeignKey(
        CalculationRun,
        on_delete=models.CASCADE,
        related_name='results',
    )
    team = models.ForeignKey(
        'simulations.Team',
        on_delete=models.CASCADE,
        related_name='simulation_results',
        null=True,
        blank=True,
    )
    session_round = models.ForeignKey(
        'rounds.SessionRound',
        on_delete=models.CASCADE,
        related_name='simulation_results',
    )
    result_type = models.CharField(max_length=100)
    visibility = models.CharField(
        max_length=20,
        choices=VisibilityPolicy.choices,
        default=VisibilityPolicy.FACILITATOR_ONLY,
    )
    payload = models.JSONField(default=dict)
    generated_at = models.DateTimeField(auto_now_add=True)
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'scoring_simulation_result'

    def __str__(self):
        return f'{self.result_type} for {self.team}'


class FitScoreResult(TimeStampedModel):
    calculation_run = models.ForeignKey(
        CalculationRun,
        on_delete=models.CASCADE,
        related_name='fit_score_results',
    )
    design_snapshot = models.ForeignKey(
        'products.ProductDesignSnapshot',
        on_delete=models.CASCADE,
        related_name='fit_score_results',
        null=True,
        blank=True,
    )
    design_draft = models.ForeignKey(
        'products.ProductDesignDraft',
        on_delete=models.CASCADE,
        related_name='fit_score_results',
        null=True,
        blank=True,
    )
    segment = models.ForeignKey(
        'market_data.CustomerSegment',
        on_delete=models.CASCADE,
        related_name='fit_score_results',
    )
    raw_score = models.DecimalField(max_digits=6, decimal_places=4)
    normalized_score = models.DecimalField(max_digits=6, decimal_places=4)
    display_score = models.DecimalField(max_digits=6, decimal_places=4)
    component_contributions = models.JSONField(default=dict)
    calculator_version = models.CharField(max_length=20)

    class Meta:
        db_table = 'scoring_fit_score'
        constraints = [
            models.UniqueConstraint(
                fields=['calculation_run', 'design_snapshot', 'segment'],
                name='unique_fit_score_per_run_design_segment',
            ),
        ]

    def __str__(self):
        return f'Fit Score {self.segment}: {self.display_score}'
