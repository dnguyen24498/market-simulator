from django.urls import path

from apps.player import views

urlpatterns = [
    path('', views.DashboardView.as_view(), name='player_dashboard'),
    path('overview/', views.SimulationOverviewView.as_view(), name='simulation_overview'),
    path('round/', views.RoundWorkspaceView.as_view(), name='round_workspace'),
    path('company-identity/', views.CompanyIdentityView.as_view(), name='company_identity'),
    path('target-segment/', views.TargetSegmentView.as_view(), name='target_segment'),
    path('customer-needs/', views.CustomerNeedsView.as_view(), name='customer_needs'),
    path('initial-capital/', views.InitialCapitalView.as_view(), name='initial_capital'),
    path('save-company-identity/', views.SaveCompanyIdentityView.as_view(), name='save_company_identity'),
    path('save-target-segment/', views.SaveTargetSegmentView.as_view(), name='save_target_segment'),
    path('product/', views.ProductDesignView.as_view(), name='product_design'),
    path('store/', views.StoreSelectionView.as_view(), name='store_selection'),
    path('fit-score/', views.FitScoreReviewView.as_view(), name='fit_score_review'),
    path('review/', views.DecisionReviewView.as_view(), name='decision_review'),
    path('submit/', views.SubmitRoundView.as_view(), name='submit_round'),
    path('results/', views.ResultsView.as_view(), name='player_results'),
    path('select-option/', views.SelectProductOptionView.as_view(), name='select_product_option'),
    path('select-location/', views.SelectLocationView.as_view(), name='select_location'),
]
