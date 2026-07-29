from django.contrib import admin

from apps.audit.models import (
    AuditLogEntry,
    DatasetImportIssue,
    DatasetImportJob,
    DomainEvent,
    FacilitatorAction,
    ResultPublication,
)


@admin.register(DomainEvent)
class DomainEventAdmin(admin.ModelAdmin):
    list_display = ('event_type', 'aggregate_type', 'aggregate_id', 'actor', 'occurred_at')
    list_filter = ('event_type', 'aggregate_type')
    search_fields = ('correlation_id',)
    readonly_fields = ('payload',)


@admin.register(AuditLogEntry)
class AuditLogEntryAdmin(admin.ModelAdmin):
    list_display = ('action', 'actor', 'target_type', 'target_id', 'ip_address', 'occurred_at')
    list_filter = ('action', 'target_type')
    search_fields = ('actor__username', 'target_type')
    readonly_fields = ('before_state', 'after_state')


@admin.register(FacilitatorAction)
class FacilitatorActionAdmin(admin.ModelAdmin):
    list_display = ('session', 'action_type', 'performed_by', 'target_team', 'created_at')
    list_filter = ('action_type',)
    search_fields = ('session__title', 'performed_by__username')


@admin.register(DatasetImportJob)
class DatasetImportJobAdmin(admin.ModelAdmin):
    list_display = ('source_filename', 'target_template', 'status', 'uploaded_by', 'completed_at')
    list_filter = ('status',)
    search_fields = ('source_filename',)
    readonly_fields = ('source_checksum', 'row_counts')


@admin.register(DatasetImportIssue)
class DatasetImportIssueAdmin(admin.ModelAdmin):
    list_display = ('import_job', 'worksheet', 'row', 'severity', 'issue_code')
    list_filter = ('severity', 'worksheet')
    search_fields = ('issue_code', 'message')


@admin.register(ResultPublication)
class ResultPublicationAdmin(admin.ModelAdmin):
    list_display = ('session_round', 'publication_type', 'audience', 'published_by', 'published_at')
    list_filter = ('publication_type', 'audience')
    search_fields = ('published_by__username',)
