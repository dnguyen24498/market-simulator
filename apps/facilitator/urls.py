from django.urls import path

from apps.facilitator import views

urlpatterns = [
    path('', views.DashboardView.as_view(), name='facilitator_dashboard'),
    path('simulations/', views.SimulationListView.as_view(), name='facilitator_simulation_list'),
    path('setup/', views.SimulationSetupView.as_view(), name='facilitator_simulation_setup'),
    path('teams/', views.TeamManagementView.as_view(), name='facilitator_team_management'),
    path('rounds/', views.RoundControlView.as_view(), name='facilitator_round_control'),
    path('rounds/config/', views.RoundConfigurationView.as_view(), name='facilitator_round_configuration'),
    path('results/', views.ResultReviewView.as_view(), name='facilitator_result_review'),
    path('audit/', views.AuditLogView.as_view(), name='facilitator_audit_log'),
]
