from django.conf import settings
from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.common.enums import InvitationStatus, PlatformRole, TeamRole
from apps.common.models import TimeStampedModel


class User(AbstractUser):
    display_name = models.CharField(max_length=150, blank=True)
    preferred_language = models.CharField(max_length=10, default='en')
    last_active_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'accounts_user'
        indexes = [
            models.Index(fields=['email']),
        ]

    def __str__(self):
        return self.display_name or self.username


class PlatformRoleAssignment(TimeStampedModel):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='platform_roles',
    )
    role = models.CharField(max_length=20, choices=PlatformRole.choices)
    granted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='granted_roles',
    )
    granted_at = models.DateTimeField(auto_now_add=True)
    revoked_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'accounts_platform_role'
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'role'],
                condition=models.Q(revoked_at__isnull=True),
                name='unique_active_role_per_user',
            ),
        ]

    def __str__(self):
        return f'{self.user} - {self.role}'


class TeamMembership(TimeStampedModel):
    team = models.ForeignKey(
        'simulations.Team',
        on_delete=models.CASCADE,
        related_name='memberships',
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='team_memberships',
    )
    role = models.CharField(max_length=20, choices=TeamRole.choices)
    joined_at = models.DateTimeField(auto_now_add=True)
    left_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'accounts_team_membership'
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'team'],
                condition=models.Q(left_at__isnull=True),
                name='unique_active_membership',
            ),
        ]

    def __str__(self):
        return f'{self.user} - {self.team} ({self.role})'


class SessionInvitation(TimeStampedModel):
    session = models.ForeignKey(
        'simulations.SimulationSession',
        on_delete=models.CASCADE,
        related_name='invitations',
    )
    team = models.ForeignKey(
        'simulations.Team',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='invitations',
    )
    email = models.EmailField()
    intended_role = models.CharField(max_length=20, choices=TeamRole.choices)
    token_hash = models.CharField(max_length=128, unique=True)
    expires_at = models.DateTimeField()
    status = models.CharField(
        max_length=20,
        choices=InvitationStatus.choices,
        default=InvitationStatus.PENDING,
    )
    accepted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='accepted_invitations',
    )
    accepted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'accounts_invitation'
        indexes = [
            models.Index(fields=['email', 'status']),
            models.Index(fields=['session', 'status']),
        ]

    def __str__(self):
        return f'Invitation to {self.email} for {self.session}'
