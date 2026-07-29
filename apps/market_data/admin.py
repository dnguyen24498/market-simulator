from django.contrib import admin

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


@admin.register(MarketDatasetVersion)
class MarketDatasetVersionAdmin(admin.ModelAdmin):
    list_display = ('template', 'version', 'status', 'effective_date', 'published_at')
    list_filter = ('status', 'template')
    search_fields = ('template__code', 'version')
    readonly_fields = ('checksum',)


@admin.register(CustomerSegment)
class CustomerSegmentAdmin(admin.ModelAdmin):
    list_display = ('code', 'display_name', 'dataset_version', 'display_order')
    list_filter = ('dataset_version',)
    search_fields = ('code', 'display_name')


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ('code', 'display_name', 'dataset_version', 'display_order', 'active')
    list_filter = ('dataset_version', 'active')
    search_fields = ('code', 'display_name')


@admin.register(RegionalMarketPotential)
class RegionalMarketPotentialAdmin(admin.ModelAdmin):
    list_display = ('region', 'segment', 'customer_quantity', 'market_share_pct')
    list_filter = ('dataset_version', 'region', 'segment')
    search_fields = ('region__display_name', 'segment__display_name')


@admin.register(SegmentEconomics)
class SegmentEconomicsAdmin(admin.ModelAdmin):
    list_display = ('segment', 'willingness_to_pay', 'expected_profit_margin', 'market_size')
    list_filter = ('dataset_version',)
    search_fields = ('segment__display_name',)


@admin.register(CustomerNeed)
class CustomerNeedAdmin(admin.ModelAdmin):
    list_display = ('code', 'name_en', 'dataset_version', 'display_order', 'influenced_by_product')
    list_filter = ('dataset_version', 'influenced_by_product')
    search_fields = ('code', 'name_en', 'name_localized')


@admin.register(CustomerNeedPreference)
class CustomerNeedPreferenceAdmin(admin.ModelAdmin):
    list_display = ('need', 'segment', 'importance_score', 'ranking', 'is_primary')
    list_filter = ('segment', 'is_primary')
    search_fields = ('need__name_en', 'segment__display_name')


@admin.register(NeedAttributeMapping)
class NeedAttributeMappingAdmin(admin.ModelAdmin):
    list_display = ('need', 'attribute_group', 'attribute_option', 'impact_weight')
    list_filter = ('need', 'attribute_group')
    search_fields = ('need__name_en',)


@admin.register(StoreLocationOption)
class StoreLocationOptionAdmin(admin.ModelAdmin):
    list_display = ('region', 'opening_cost', 'recurring_cost', 'active')
    list_filter = ('dataset_version', 'active', 'region')
    search_fields = ('region__display_name',)
