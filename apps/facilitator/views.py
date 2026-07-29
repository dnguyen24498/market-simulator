from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'facilitator/dashboard.html'


class SimulationListView(LoginRequiredMixin, TemplateView):
    template_name = 'facilitator/simulation_list.html'


class SimulationSetupView(LoginRequiredMixin, TemplateView):
    template_name = 'facilitator/simulation_setup.html'


class TeamManagementView(LoginRequiredMixin, TemplateView):
    template_name = 'facilitator/team_management.html'


class RoundControlView(LoginRequiredMixin, TemplateView):
    template_name = 'facilitator/round_control.html'


class RoundConfigurationView(LoginRequiredMixin, TemplateView):
    template_name = 'facilitator/round_configuration.html'


class ResultReviewView(LoginRequiredMixin, TemplateView):
    template_name = 'facilitator/result_review.html'


class AuditLogView(LoginRequiredMixin, TemplateView):
    template_name = 'facilitator/audit_log.html'
