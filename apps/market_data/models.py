from django.conf import settings
from django.db import models

from apps.common.enums import CustomerSegmentCode, DatasetStatus
from apps.common.models import TimeStampedModel


class MarketDatasetVersion(TimeStampedModel):
    template = models.ForeignKey(
        'simulations.SimulationTemplate',
        on_delete=models.CASCADE,
        related_name='market_datasets',
    )
    version = models.CharField(max_length=20)
    status = models.CharField(
        max_length=20,
        choices=DatasetStatus.choices,
        default=DatasetStatus.DRAFT,
    )
    effective_date = models.DateField(null=True, blank=True)
    source_filename = models.CharField(max_length=200, blank=True)
    source_note = models.TextField(blank=True)
    checksum = models.CharField(max_length=64)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_datasets',
    )
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_datasets',
    )
    published_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'market_data_dataset_version'
        constraints = [
            models.UniqueConstraint(
                fields=['template', 'version'],
                name='unique_dataset_version',
            ),
        ]

    def __str__(self):
        return f'{self.template.code} dataset {self.version}'


class CustomerSegment(TimeStampedModel):
    dataset_version = models.ForeignKey(
        MarketDatasetVersion,
        on_delete=models.CASCADE,
        related_name='segments',
    )
    code = models.CharField(max_length=20, choices=CustomerSegmentCode.choices)
    display_name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    presentation_metadata = models.JSONField(default=dict)

    class Meta:
        db_table = 'market_data_segment'
        constraints = [
            models.UniqueConstraint(
                fields=['dataset_version', 'code'],
                name='unique_segment_code_per_dataset',
            ),
        ]

    def __str__(self):
        return self.display_name


class Region(TimeStampedModel):
    dataset_version = models.ForeignKey(
        MarketDatasetVersion,
        on_delete=models.CASCADE,
        related_name='regions',
    )
    code = models.CharField(max_length=20)
    display_name = models.CharField(max_length=100)
    display_order = models.PositiveSmallIntegerField(default=0)
    active = models.BooleanField(default=True)
    geographic_metadata = models.JSONField(default=dict)

    class Meta:
        db_table = 'market_data_region'
        constraints = [
            models.UniqueConstraint(
                fields=['dataset_version', 'code'],
                name='unique_region_code_per_dataset',
            ),
        ]

    def __str__(self):
        return self.display_name


class RegionalMarketPotential(TimeStampedModel):
    dataset_version = models.ForeignKey(
        MarketDatasetVersion,
        on_delete=models.CASCADE,
        related_name='regional_potentials',
    )
    region = models.ForeignKey(
        Region,
        on_delete=models.CASCADE,
        related_name='market_potentials',
    )
    segment = models.ForeignKey(
        CustomerSegment,
        on_delete=models.CASCADE,
        related_name='regional_potentials',
    )
    market_share_pct = models.DecimalField(max_digits=5, decimal_places=2)
    customer_quantity = models.PositiveIntegerField()
    regional_elasticity = models.DecimalField(max_digits=5, decimal_places=2, default=1.0)

    class Meta:
        db_table = 'market_data_regional_potential'
        constraints = [
            models.UniqueConstraint(
                fields=['dataset_version', 'region', 'segment'],
                name='unique_region_segment_potential',
            ),
        ]

    def __str__(self):
        return f'{self.region} / {self.segment}'


class SegmentEconomics(TimeStampedModel):
    dataset_version = models.ForeignKey(
        MarketDatasetVersion,
        on_delete=models.CASCADE,
        related_name='segment_economics',
    )
    segment = models.ForeignKey(
        CustomerSegment,
        on_delete=models.CASCADE,
        related_name='economics',
    )
    willingness_to_pay = models.PositiveBigIntegerField()
    reference_production_cost = models.PositiveBigIntegerField(null=True, blank=True)
    expected_profit = models.PositiveBigIntegerField(null=True, blank=True)
    expected_profit_margin = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    total_addressable_revenue = models.PositiveBigIntegerField(null=True, blank=True)
    price_elasticity = models.DecimalField(max_digits=5, decimal_places=2, default=1.0)
    market_size = models.PositiveIntegerField(null=True, blank=True)

    class Meta:
        db_table = 'market_data_segment_economics'
        constraints = [
            models.UniqueConstraint(
                fields=['dataset_version', 'segment'],
                name='unique_segment_economics',
            ),
        ]

    def __str__(self):
        return f'{self.segment} economics'


class CustomerNeed(TimeStampedModel):
    dataset_version = models.ForeignKey(
        MarketDatasetVersion,
        on_delete=models.CASCADE,
        related_name='customer_needs',
    )
    code = models.CharField(max_length=50)
    name_en = models.CharField(max_length=200)
    name_localized = models.CharField(max_length=200, blank=True)
    description = models.TextField(blank=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    influenced_by_product = models.BooleanField(default=True)

    class Meta:
        db_table = 'market_data_customer_need'
        constraints = [
            models.UniqueConstraint(
                fields=['dataset_version', 'code'],
                name='unique_need_code_per_dataset',
            ),
        ]

    def __str__(self):
        return self.name_en


class CustomerNeedPreference(TimeStampedModel):
    need = models.ForeignKey(
        CustomerNeed,
        on_delete=models.CASCADE,
        related_name='segment_preferences',
    )
    segment = models.ForeignKey(
        CustomerSegment,
        on_delete=models.CASCADE,
        related_name='need_preferences',
    )
    importance_score = models.DecimalField(max_digits=5, decimal_places=2)
    ranking = models.PositiveSmallIntegerField()
    weighted_average = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    is_primary = models.BooleanField(default=False)

    class Meta:
        db_table = 'market_data_need_preference'
        constraints = [
            models.UniqueConstraint(
                fields=['need', 'segment'],
                name='unique_need_segment_preference',
            ),
        ]

    def __str__(self):
        return f'{self.need} for {self.segment}'


class NeedAttributeMapping(TimeStampedModel):
    need = models.ForeignKey(
        CustomerNeed,
        on_delete=models.CASCADE,
        related_name='attribute_mappings',
    )
    attribute_group = models.ForeignKey(
        'products.ProductAttributeGroup',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='need_mappings',
    )
    attribute_option = models.ForeignKey(
        'products.ProductAttributeOption',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='need_mappings',
    )
    impact_description = models.TextField(blank=True)
    impact_weight = models.DecimalField(max_digits=5, decimal_places=2, default=1.0)
    explanatory_text = models.TextField(blank=True)

    class Meta:
        db_table = 'market_data_need_attribute_mapping'

    def __str__(self):
        return f'{self.need} → {self.attribute_option or self.attribute_group}'


class StoreLocationOption(TimeStampedModel):
    dataset_version = models.ForeignKey(
        MarketDatasetVersion,
        on_delete=models.CASCADE,
        related_name='store_locations',
    )
    region = models.ForeignKey(
        Region,
        on_delete=models.CASCADE,
        related_name='store_options',
    )
    opening_cost = models.PositiveBigIntegerField()
    recurring_cost = models.PositiveBigIntegerField()
    active = models.BooleanField(default=True)
    capacity = models.PositiveIntegerField(null=True, blank=True)
    market_access_modifier = models.DecimalField(max_digits=5, decimal_places=2, default=1.0)

    class Meta:
        db_table = 'market_data_store_location'

    def __str__(self):
        return f'{self.region.display_name} store (open: {self.opening_cost:,}, recurring: {self.recurring_cost:,})'
