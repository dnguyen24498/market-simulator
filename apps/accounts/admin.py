from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from apps.accounts.models import PlatformRoleAssignment, SessionInvitation, TeamMembership, User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'display_name', 'is_active', 'is_staff', 'last_active_at')
    search_fields = ('username', 'email', 'display_name')
    list_filter = ('is_active', 'is_staff', 'is_superuser')


@admin.register(PlatformRoleAssignment)
class PlatformRoleAssignmentAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'granted_by', 'granted_at', 'revoked_at')
    list_filter = ('role',)
    search_fields = ('user__username', 'user__email')


@admin.register(TeamMembership)
class TeamMembershipAdmin(admin.ModelAdmin):
    list_display = ('user', 'team', 'role', 'is_active', 'joined_at')
    list_filter = ('role', 'is_active')
    search_fields = ('user__username', 'team__display_label')


@admin.register(SessionInvitation)
class SessionInvitationAdmin(admin.ModelAdmin):
    list_display = ('email', 'session', 'intended_role', 'status', 'expires_at')
    list_filter = ('status', 'intended_role')
    search_fields = ('email', 'session__title')
