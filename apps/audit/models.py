from django.conf import settings
from django.db import models

from apps.common.enums import PublicationType
from apps.common.models import TimeStampedModel


class DomainEvent(TimeStampedModel):
    event_type = models.CharField(max_length=100)
    aggregate_type = models.CharField(max_length=100)
    aggregate_id = models.PositiveBigIntegerField()
    aggregate_revision = models.PositiveIntegerField(null=True, blank=True)
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='domain_events',
    )
    session = models.ForeignKey(
        'simulations.SimulationSession',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='domain_events',
    )
    team = models.ForeignKey(
        'simulations.Team',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='domain_events',
    )
    occurred_at = models.DateTimeField(auto_now_add=True)
    payload = models.JSONField(default=dict)
    correlation_id = models.CharField(max_length=100, blank=True)

    class Meta:
        db_table = 'audit_domain_event'
        indexes = [
            models.Index(fields=['event_type', 'occurred_at']),
            models.Index(fields=['aggregate_type', 'aggregate_id']),
            models.Index(fields=['session', 'occurred_at']),
            models.Index(fields=['correlation_id']),
        ]

    def __str__(self):
        return f'{self.event_type} at {self.occurred_at}'


class AuditLogEntry(TimeStampedModel):
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='audit_logs',
    )
    action = models.CharField(max_length=100)
    target_type = models.CharField(max_length=100)
    target_id = models.PositiveBigIntegerField()
    before_state = models.JSONField(default=dict)
    after_state = models.JSONField(default=dict)
    reason = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    occurred_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'audit_log_entry'
        indexes = [
            models.Index(fields=['action', 'occurred_at']),
            models.Index(fields=['target_type', 'target_id']),
            models.Index(fields=['actor', 'occurred_at']),
        ]

    def __str__(self):
        return f'{self.action} by {self.actor} at {self.occurred_at}'


class FacilitatorAction(TimeStampedModel):
    session = models.ForeignKey(
        'simulations.SimulationSession',
        on_delete=models.CASCADE,
        related_name='facilitator_actions',
    )
    session_round = models.ForeignKey(
        'rounds.SessionRound',
        on_delete=models.CASCADE,
        related_name='facilitator_actions',
        null=True,
        blank=True,
    )
    performed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='facilitator_actions',
    )
    action_type = models.CharField(max_length=100)
    target_team = models.ForeignKey(
        'simulations.Team',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='facilitator_actions',
    )
    reason = models.TextField(blank=True)
    metadata = models.JSONField(default=dict)

    class Meta:
        db_table = 'audit_facilitator_action'
        indexes = [
            models.Index(fields=['session', 'action_type']),
            models.Index(fields=['session_round', 'action_type']),
        ]

    def __str__(self):
        return f'{self.action_type} by {self.performed_by}'


class DatasetImportJob(TimeStampedModel):
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='import_jobs',
    )
    source_filename = models.CharField(max_length=200)
    source_checksum = models.CharField(max_length=64)
    target_template = models.ForeignKey(
        'simulations.SimulationTemplate',
        on_delete=models.CASCADE,
        related_name='import_jobs',
    )
    status = models.CharField(max_length=20, default='PENDING')
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_dataset_version = models.ForeignKey(
        'market_data.MarketDatasetVersion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='import_jobs',
    )
    row_counts = models.JSONField(default=dict)

    class Meta:
        db_table = 'audit_import_job'

    def __str__(self):
        return f'Import {self.source_filename}'


class DatasetImportIssue(TimeStampedModel):
    import_job = models.ForeignKey(
        DatasetImportJob,
        on_delete=models.CASCADE,
        related_name='issues',
    )
    worksheet = models.CharField(max_length=100)
    row = models.PositiveIntegerField(null=True, blank=True)
    column = models.CharField(max_length=50, blank=True)
    severity = models.CharField(max_length=20)
    issue_code = models.CharField(max_length=50)
    message = models.TextField()
    raw_value = models.TextField(blank=True)

    class Meta:
        db_table = 'audit_import_issue'

    def __str__(self):
        return f'{self.severity}: {self.issue_code} ({self.worksheet})'


class ResultPublication(TimeStampedModel):
    session_round = models.ForeignKey(
        'rounds.SessionRound',
        on_delete=models.CASCADE,
        related_name='publications',
    )
    publication_type = models.CharField(
        max_length=20,
        choices=PublicationType.choices,
    )
    audience = models.CharField(max_length=20, default='ALL')
    published_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='publications',
    )
    published_at = models.DateTimeField(auto_now_add=True)
    withdrawn_at = models.DateTimeField(null=True, blank=True)
    included_result_versions = models.JSONField(default=list)

    class Meta:
        db_table = 'audit_publication'

    def __str__(self):
        return f'{self.publication_type} for {self.session_round}'
