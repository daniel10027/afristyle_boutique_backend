from datetime import datetime, timedelta
from django.db.models import Count, Sum, Avg, Q
from django.utils import timezone
from collections import defaultdict
import json

from marketing.models import Coupon
from orders.models import Order


class AdvancedAnalyticsService:

    @staticmethod
    def get_sales_analytics(start_date, end_date):
        """Analyse détaillée des ventes"""
        from orders.models import Order, OrderStatus

        # Données de base
        orders = Order.objects.filter(
            created_at__range=[start_date, end_date],
            status__in=[OrderStatus.CONFIRMED, OrderStatus.SHIPPED, OrderStatus.DELIVERED]
        )

        total_revenue = orders.aggregate(Sum('total'))['total__sum'] or 0
        total_orders = orders.count()
        avg_order_value = orders.aggregate(Avg('total'))['total__avg'] or 0

        # Ventes par période (pour graphique)
        sales_by_period = orders.extra(
            {'period': "date(created_at)"}
        ).values('period').annotate(
            revenue=Sum('total'),
            orders=Count('id')
        ).order_by('period')

        # Produits les plus vendus
        from orders.models import OrderItem
        top_products = OrderItem.objects.filter(
            order__in=orders
        ).values(
            'product__name', 'product__category__name'
        ).annotate(
            quantity=Sum('quantity'),
            revenue=Sum('subtotal')
        ).order_by('-revenue')[:10]

        return {
            'total_revenue': total_revenue,
            'total_orders': total_orders,
            'avg_order_value': avg_order_value,
            'sales_by_period': list(sales_by_period),
            'top_products': list(top_products)
        }

    @staticmethod
    def get_customer_analytics(start_date, end_date):
        """Analyse du comportement client"""
        from users.models import User
        from orders.models import Order

        # Nouveaux clients
        new_customers = User.objects.filter(
            date_joined__range=[start_date, end_date]
        ).count()

        # Clients actifs (ayant passé commande)
        active_customers = Order.objects.filter(
            created_at__range=[start_date, end_date]
        ).values('user').distinct().count()

        # Taux de rétention
        previous_period_start = start_date - (end_date - start_date)
        previous_customers = Order.objects.filter(
            created_at__range=[previous_period_start, start_date - timedelta(days=1)]
        ).values('user').distinct()

        returning_customers = Order.objects.filter(
            created_at__range=[start_date, end_date],
            user__in=previous_customers
        ).values('user').distinct().count()

        retention_rate = (returning_customers / previous_customers.count() * 100) if previous_customers else 0

        return {
            'new_customers': new_customers,
            'active_customers': active_customers,
            'retention_rate': round(retention_rate, 2)
        }

    @staticmethod
    def get_marketing_analytics(start_date, end_date):
        """Analyse des performances marketing"""
        from marketing.models import Promotion

        # Performances des promotions
        active_promotions = Promotion.objects.filter(
            is_active=True,
            start_at__lte=end_date,
            end_at__gte=start_date
        )

        promotion_data = []
        for promo in active_promotions:
            orders_with_promo = Order.objects.filter(
                created_at__range=[start_date, end_date],
                payment_data__promotions__contains=[promo.id]
            )
            revenue = orders_with_promo.aggregate(Sum('total'))['total__sum'] or 0

            promotion_data.append({
                'name': promo.name,
                'revenue': revenue,
                'orders_count': orders_with_promo.count()
            })

        # Performance des coupons
        coupons_used = Coupon.objects.filter(
            usage_count__gt=0
        ).annotate(
            total_discount=Sum('orders__total')
        ).order_by('-usage_count')[:10]

        return {
            'promotions': promotion_data,
            'top_coupons': list(coupons_used.values('code', 'usage_count', 'total_discount'))
        }
