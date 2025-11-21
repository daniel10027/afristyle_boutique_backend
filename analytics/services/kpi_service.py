from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import List

from django.contrib.auth import get_user_model
from django.db.models import Sum, Count
from django.utils import timezone

from orders.models import Order, OrderStatus
from catalog.models import Product

User = get_user_model()


@dataclass
class KPIData:
    total_revenue: Decimal
    total_orders: int
    new_customers: int
    conversion_rate: float
    top_products: list[dict]


class AnalyticsService:
    @staticmethod
    def get_kpis(start: datetime, end: datetime) -> KPIData:
        orders = Order.objects.filter(
            status__in=[OrderStatus.CONFIRMED, OrderStatus.SHIPPED, OrderStatus.DELIVERED],
            created_at__gte=start,
            created_at__lte=end,
        )

        total_revenue = orders.aggregate(s=Sum("total"))["s"] or Decimal("0.00")
        total_orders = orders.count()

        new_customers = (
            User.objects.filter(date_joined__gte=start, date_joined__lte=end).count()
        )

        # Conversion rate basique : commandes / visiteurs (ici on prend new_users comme proxy)
        conversion_rate = float(total_orders) / new_customers if new_customers else 0.0

        # Produits les plus vendus
        from orders.models import OrderItem

        top_products_raw = (
            OrderItem.objects.filter(order__in=orders)
            .values("product_id", "product__name")
            .annotate(qty=Sum("quantity"))
            .order_by("-qty")[:10]
        )
        top_products = [
            {"product_id": row["product_id"], "name": row["product__name"], "quantity": row["qty"]}
            for row in top_products_raw
        ]

        return KPIData(
            total_revenue=total_revenue,
            total_orders=total_orders,
            new_customers=new_customers,
            conversion_rate=conversion_rate,
            top_products=top_products,
        )
