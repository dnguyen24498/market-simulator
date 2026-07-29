from django.contrib import admin

from apps.products.models import (
    OptionSegmentAffinity,
    ProductAttributeGroup,
    ProductAttributeOption,
    ProductDesignDraft,
    ProductDesignSelection,
    ProductDesignSelectionSnapshot,
    ProductDesignSnapshot,
)


@admin.register(ProductAttributeGroup)
class ProductAttributeGroupAdmin(admin.ModelAdmin):
    list_display = ('code', 'display_name', 'dataset_version', 'display_order', 'required')
    list_filter = ('dataset_version', 'required')
    search_fields = ('code', 'display_name')


@admin.register(ProductAttributeOption)
class ProductAttributeOptionAdmin(admin.ModelAdmin):
    list_display = ('code', 'display_name', 'attribute_group', 'unit_cost', 'active', 'display_order')
    list_filter = ('attribute_group', 'active')
    search_fields = ('code', 'display_name')


@admin.register(OptionSegmentAffinity)
class OptionSegmentAffinityAdmin(admin.ModelAdmin):
    list_display = ('option', 'segment', 'affinity_score', 'dataset_version')
    list_filter = ('dataset_version', 'segment')
    search_fields = ('option__display_name', 'segment__display_name')


@admin.register(ProductDesignDraft)
class ProductDesignDraftAdmin(admin.ModelAdmin):
    list_display = ('name', 'team_round', 'state', 'unit_cost', 'revision')
    list_filter = ('state',)
    search_fields = ('name',)


@admin.register(ProductDesignSelection)
class ProductDesignSelectionAdmin(admin.ModelAdmin):
    list_display = ('design', 'attribute_group', 'selected_option', 'selection_order')
    search_fields = ('design__name',)


@admin.register(ProductDesignSnapshot)
class ProductDesignSnapshotAdmin(admin.ModelAdmin):
    list_display = ('submission', 'total_unit_cost', 'source_draft_revision')
    list_filter = ('dataset_version',)
    readonly_fields = ('calculation_trace_checksum',)


@admin.register(ProductDesignSelectionSnapshot)
class ProductDesignSelectionSnapshotAdmin(admin.ModelAdmin):
    list_display = ('design_snapshot', 'attribute_group_code', 'option_code', 'unit_cost')
    search_fields = ('attribute_group_code', 'option_code')
