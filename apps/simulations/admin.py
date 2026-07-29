from django.contrib import admin

from apps.simulations.models import (
    CompanyProfile,
    RulesetVersion,
    SessionStaffAssignment,
    SimulationSession,
    SimulationTemplate,
    Team,
)


@admin.register(SimulationTemplate)
class SimulationTemplateAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'status', 'default_currency', 'published_at')
    list_filter = ('status',)
    search_fields = ('code', 'name')


@admin.register(RulesetVersion)
class RulesetVersionAdmin(admin.ModelAdmin):
    list_display = ('simulation_template', 'version', 'status', 'published_at')
    list_filter = ('status',)
    search_fields = ('simulation_template__code', 'version')
    readonly_fields = ('checksum',)


@admin.register(SimulationSession)
class SimulationSessionAdmin(admin.ModelAdmin):
    list_display = ('title', 'simulation_template', 'facilitator', 'status', 'starts_at', 'ends_at')
    list_filter = ('status', 'simulation_template')
    search_fields = ('title', 'join_code')


@admin.register(SessionStaffAssignment)
class SessionStaffAssignmentAdmin(admin.ModelAdmin):
    list_display = ('session', 'user', 'role', 'active_from', 'active_until')
    list_filter = ('role',)
    search_fields = ('session__title', 'user__username')


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('display_label', 'session', 'status', 'created_at')
    list_filter = ('status',)
    search_fields = ('display_label', 'session__title')


@admin.register(CompanyProfile)
class CompanyProfileAdmin(admin.ModelAdmin):
    list_display = ('company_name', 'team', 'target_segment', 'effective_at')
    search_fields = ('company_name', 'team__display_label')
    list_filter = ('target_segment',)
