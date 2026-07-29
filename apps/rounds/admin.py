from django.contrib import admin

from apps.rounds.models import (
    RoundDefinition,
    RoundStepDefinition,
    SessionRound,
    StepDependency,
    TeamRound,
    TeamStepProgress,
)


@admin.register(RoundDefinition)
class RoundDefinitionAdmin(admin.ModelAdmin):
    list_display = ('code', 'title', 'simulation_template', 'ordinal', 'enabled')
    list_filter = ('enabled', 'simulation_template')
    search_fields = ('code', 'title')
    ordering = ('simulation_template', 'ordinal')


class RoundStepDefinitionInline(admin.TabularInline):
    model = RoundStepDefinition
    extra = 0
    ordering = ('display_order',)


@admin.register(StepDependency)
class StepDependencyAdmin(admin.ModelAdmin):
    list_display = ('predecessor', 'successor', 'dependency_type')
    list_filter = ('dependency_type',)
    autocomplete_fields = ('predecessor', 'successor')


@admin.register(RoundStepDefinition)
class RoundStepDefinitionAdmin(admin.ModelAdmin):
    list_display = ('code', 'title', 'round_definition', 'display_order', 'department', 'required', 'enabled')
    list_filter = ('department', 'required', 'enabled', 'step_type')
    search_fields = ('code', 'title')


@admin.register(SessionRound)
class SessionRoundAdmin(admin.ModelAdmin):
    list_display = ('session', 'round_definition', 'status', 'opens_at', 'due_at', 'locked_at')
    list_filter = ('status',)
    search_fields = ('session__title', 'round_definition__title')


@admin.register(TeamRound)
class TeamRoundAdmin(admin.ModelAdmin):
    list_display = ('team', 'session_round', 'state', 'completion_percentage', 'last_activity_at')
    list_filter = ('state',)
    search_fields = ('team__display_label',)


@admin.register(TeamStepProgress)
class TeamStepProgressAdmin(admin.ModelAdmin):
    list_display = ('team_round', 'step_definition', 'state', 'completed_at')
    list_filter = ('state',)
    search_fields = ('team_round__team__display_label',)
