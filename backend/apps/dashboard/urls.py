from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/summary/', views.DashboardSummaryView.as_view(), name='dashboard-summary'),
    path('analytics/hourly/', views.HourlyUsageView.as_view(), name='hourly-usage'),
    path('dashboard/zones/', views.ZoneListView.as_view(), name='zone-list'),
    path('dashboard/facilities/', views.FacilityListView.as_view(), name='facility-list'),
]
