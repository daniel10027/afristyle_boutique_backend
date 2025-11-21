from django.urls import path
from analytics.api.views import DashboardKPIView

urlpatterns = [
    path("dashboard/", DashboardKPIView.as_view(), name="analytics-dashboard"),
]
