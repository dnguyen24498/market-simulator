from django.contrib import admin

from apps.scoring.models import CalculationRun, FitScoreResult, SimulationResult


@admin.register(CalculationRun)
class CalculationRunAdmin(admin.ModelAdmin):
    list_display = ('calculator_code', 'status', 'submission', 'execution_completed_at')
    list_filter = ('status', 'calculator_code')
    search_fields = ('idempotency_key',)
    readonly_fields = ('input_snapshot', 'output_snapshot', 'trace', 'idempotency_key')


@admin.register(SimulationResult)
class SimulationResultAdmin(admin.ModelAdmin):
    list_display = ('result_type', 'team', 'session_round', 'visibility', 'generated_at')
    list_filter = ('result_type', 'visibility')
    search_fields = ('team__display_label',)


@admin.register(FitScoreResult)
class FitScoreResultAdmin(admin.ModelAdmin):
    list_display = ('segment', 'display_score', 'raw_score', 'calculator_version')
    list_filter = ('segment', 'calculator_version')
    search_fields = ('segment__display_name',)
