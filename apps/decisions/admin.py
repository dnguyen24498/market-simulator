from django.contrib import admin

from apps.decisions.models import (
    CompanyIdentityDecisionDraft,
    DecisionDraft,
    DecisionSnapshot,
    DecisionValidationResult,
    RoundSubmission,
    Store,
    StoreOpeningDecisionDraft,
    StoreOpeningSelectionDraft,
    TargetSegmentDecisionDraft,
)


@admin.register(DecisionDraft)
class DecisionDraftAdmin(admin.ModelAdmin):
    list_display = ('team_round', 'step_definition', 'validation_state', 'revision')
    list_filter = ('validation_state',)
    search_fields = ('team_round__team__display_label',)


@admin.register(DecisionValidationResult)
class DecisionValidationResultAdmin(admin.ModelAdmin):
    list_display = ('draft', 'valid', 'error_code', 'severity', 'evaluated_rule')
    list_filter = ('valid', 'severity')


@admin.register(RoundSubmission)
class RoundSubmissionAdmin(admin.ModelAdmin):
    list_display = ('team_round', 'revision', 'status', 'submitted_by', 'submitted_at')
    list_filter = ('status',)
    search_fields = ('team_round__team__display_label',)
    readonly_fields = ('input_checksum',)


@admin.register(DecisionSnapshot)
class DecisionSnapshotAdmin(admin.ModelAdmin):
    list_display = ('submission', 'step_code', 'snapshot_type', 'schema_version')
    list_filter = ('step_code',)
    readonly_fields = ('payload_checksum',)


@admin.register(CompanyIdentityDecisionDraft)
class CompanyIdentityDecisionDraftAdmin(admin.ModelAdmin):
    list_display = ('team_round', 'proposed_company_name', 'validation_state')
    search_fields = ('proposed_company_name',)


@admin.register(TargetSegmentDecisionDraft)
class TargetSegmentDecisionDraftAdmin(admin.ModelAdmin):
    list_display = ('team_round', 'selected_segment')
    list_filter = ('selected_segment',)


@admin.register(StoreOpeningDecisionDraft)
class StoreOpeningDecisionDraftAdmin(admin.ModelAdmin):
    list_display = ('team_round', 'state', 'estimated_one_time_cost', 'estimated_recurring_cost')
    list_filter = ('state',)


@admin.register(StoreOpeningSelectionDraft)
class StoreOpeningSelectionDraftAdmin(admin.ModelAdmin):
    list_display = ('store_decision', 'location', 'selected')
    list_filter = ('selected',)


@admin.register(Store)
class StoreAdmin(admin.ModelAdmin):
    list_display = ('team', 'region', 'status', 'opening_cost', 'recurring_cost')
    list_filter = ('status',)
    search_fields = ('team__display_label', 'region__display_name')
