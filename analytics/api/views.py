from datetime import datetime, timedelta

from django.utils import timezone
from rest_framework import generics, permissions
from rest_framework.response import Response

from analytics.api.serializers import KPIResponseSerializer
from analytics.services.kpi_service import AnalyticsService
from core.services.dashboard import AdvancedAnalyticsService


class DashboardKPIView(generics.GenericAPIView):
    permission_classes = [permissions.IsAdminUser]
    serializer_class = KPIResponseSerializer

    def get(self, request, *args, **kwargs):
        start = request.query_params.get("start")
        end = request.query_params.get("end")
        if not start or not end:
            # Par défaut : dernier mois
            from django.utils import timezone
            from datetime import timedelta

            end_dt = timezone.now()
            start_dt = end_dt - timedelta(days=30)
        else:
            start_dt = datetime.fromisoformat(start)
            end_dt = datetime.fromisoformat(end)

        kpis = AnalyticsService.get_kpis(start_dt, end_dt)
        data = {
            "total_revenue": str(kpis.total_revenue),
            "total_orders": kpis.total_orders,
            "new_customers": kpis.new_customers,
            "conversion_rate": kpis.conversion_rate,
            "top_products": kpis.top_products,
        }
        return Response(data)



class AdvancedAnalyticsView(generics.GenericAPIView):
    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        # Période par défaut : dernier mois
        end_date = timezone.now()
        start_date = end_date - timedelta(days=30)

        # Récupération des paramètres
        period = request.query_params.get('period', 'month')
        if period == 'week':
            start_date = end_date - timedelta(days=7)
        elif period == 'quarter':
            start_date = end_date - timedelta(days=90)
        elif period == 'year':
            start_date = end_date - timedelta(days=365)

        sales_data = AdvancedAnalyticsService.get_sales_analytics(start_date, end_date)
        customer_data = AdvancedAnalyticsService.get_customer_analytics(start_date, end_date)
        marketing_data = AdvancedAnalyticsService.get_marketing_analytics(start_date, end_date)

        return Response({
            'period': {
                'start': start_date,
                'end': end_date
            },
            'sales': sales_data,
            'customers': customer_data,
            'marketing': marketing_data
        })