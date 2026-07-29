from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin

from apps.common.enums import PlatformRole


class FacilitatorPermissionMixin(LoginRequiredMixin, UserPassesTestMixin):
    raise_exception = True

    def test_func(self):
        user = self.request.user
        if user.is_superuser:
            return True
        return user.platform_roles.filter(
            role__in=[PlatformRole.MANAGER, PlatformRole.FACILITATOR, PlatformRole.PLATFORM_ADMIN],
            revoked_at__isnull=True,
        ).exists()
