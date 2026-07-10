from django.urls import path

from analytics.views import AnalyticsView, DashboardView

urlpatterns = [
    path('dashboard', DashboardView.as_view(), name='dashboard'),
    path('analytics', AnalyticsView.as_view(), name='analytics'),
]
