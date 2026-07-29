from django.db import models

from apps.common.enums import ProductAttributeGroupCode
from apps.common.models import TimeStampedModel


class ProductAttributeGroup(TimeStampedModel):
    dataset_version = models.ForeignKey(
        'market_data.MarketDatasetVersion',
        on_delete=models.CASCADE,
        related_name='product_attribute_groups',
    )
    code = models.CharField(max_length=20, choices=ProductAttributeGroupCode.choices)
    display_name = models.CharField(max_length=100)
    display_order = models.PositiveSmallIntegerField(default=0)
    min_selections = models.PositiveSmallIntegerField(default=1)
    max_selections = models.PositiveSmallIntegerField(default=1)
    required = models.BooleanField(default=True)

    class Meta:
        db_table = 'products_attribute_group'
        constraints = [
            models.UniqueConstraint(
                fields=['dataset_version', 'code'],
                name='unique_group_code_per_dataset',
            ),
        ]

    def __str__(self):
        return self.display_name


class ProductAttributeOption(TimeStampedModel):
    attribute_group = models.ForeignKey(
        ProductAttributeGroup,
        on_delete=models.CASCADE,
        related_name='options',
    )
    code = models.CharField(max_length=50)
    display_name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    unit_cost = models.PositiveBigIntegerField(default=0)
    active = models.BooleanField(default=True)
    display_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        db_table = 'products_attribute_option'
        constraints = [
            models.UniqueConstraint(
                fields=['attribute_group', 'code'],
                name='unique_option_code_per_group',
            ),
        ]

    def __str__(self):
        return self.display_name


class OptionSegmentAffinity(TimeStampedModel):
    option = models.ForeignKey(
        ProductAttributeOption,
        on_delete=models.CASCADE,
        related_name='segment_affinities',
    )
    segment = models.ForeignKey(
        'market_data.CustomerSegment',
        on_delete=models.CASCADE,
        related_name='option_affinities',
    )
    affinity_score = models.DecimalField(max_digits=4, decimal_places=3)
    dataset_version = models.ForeignKey(
        'market_data.MarketDatasetVersion',
        on_delete=models.CASCADE,
        related_name='option_affinities',
    )

    class Meta:
        db_table = 'products_option_affinity'
        constraints = [
            models.UniqueConstraint(
                fields=['option', 'segment', 'dataset_version'],
                name='unique_affinity_per_option_segment_version',
            ),
        ]

    def __str__(self):
        return f'{self.option} → {self.segment}: {self.affinity_score}'


class ProductDesignDraft(TimeStampedModel):
    team_round = models.ForeignKey(
        'rounds.TeamRound',
        on_delete=models.CASCADE,
        related_name='product_designs',
    )
    name = models.CharField(max_length=100, blank=True)
    revision = models.PositiveIntegerField(default=1)
    state = models.CharField(max_length=20, default='DRAFT')
    unit_cost = models.PositiveBigIntegerField(null=True, blank=True)
    last_calculated_at = models.DateTimeField(null=True, blank=True)
    lock_version = models.PositiveIntegerField(default=1)

    class Meta:
        db_table = 'products_design_draft'

    def __str__(self):
        return f'{self.name or "Design"} v{self.revision}'


class ProductDesignSelection(TimeStampedModel):
    design = models.ForeignKey(
        ProductDesignDraft,
        on_delete=models.CASCADE,
        related_name='selections',
    )
    attribute_group = models.ForeignKey(
        ProductAttributeGroup,
        on_delete=models.PROTECT,
        related_name='design_selections',
    )
    selected_option = models.ForeignKey(
        ProductAttributeOption,
        on_delete=models.PROTECT,
        related_name='design_selections',
    )
    selection_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        db_table = 'products_design_selection'
        constraints = [
            models.UniqueConstraint(
                fields=['design', 'attribute_group'],
                name='unique_selection_per_group',
            ),
        ]

    def __str__(self):
        return f'{self.attribute_group}: {self.selected_option}'


class ProductDesignSnapshot(TimeStampedModel):
    submission = models.ForeignKey(
        'decisions.RoundSubmission',
        on_delete=models.CASCADE,
        related_name='product_snapshots',
    )
    source_draft_revision = models.PositiveIntegerField()
    total_unit_cost = models.PositiveBigIntegerField()
    dataset_version = models.ForeignKey(
        'market_data.MarketDatasetVersion',
        on_delete=models.PROTECT,
        related_name='product_snapshots',
    )
    ruleset_version = models.ForeignKey(
        'simulations.RulesetVersion',
        on_delete=models.PROTECT,
        related_name='product_snapshots',
    )
    calculation_trace_checksum = models.CharField(max_length=64, blank=True)

    class Meta:
        db_table = 'products_design_snapshot'

    def __str__(self):
        return f'Design snapshot for {self.submission}'


class ProductDesignSelectionSnapshot(TimeStampedModel):
    design_snapshot = models.ForeignKey(
        ProductDesignSnapshot,
        on_delete=models.CASCADE,
        related_name='selection_snapshots',
    )
    attribute_group_code = models.CharField(max_length=20)
    attribute_group_name = models.CharField(max_length=100)
    option_code = models.CharField(max_length=50)
    option_name = models.CharField(max_length=100)
    unit_cost = models.PositiveBigIntegerField()
    affinity_values = models.JSONField(default=dict)

    class Meta:
        db_table = 'products_design_selection_snapshot'

    def __str__(self):
        return f'{self.attribute_group_code}: {self.option_code}'
