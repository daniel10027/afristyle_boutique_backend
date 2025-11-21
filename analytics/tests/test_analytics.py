from django.test import TestCase
from django.contrib.auth import get_user_model
from django.utils import timezone
from datetime import timedelta
from analytics.services.kpi_service import AnalyticsService
from orders.models import Order, OrderStatus
from catalog.models import Product, Category

User = get_user_model()


class AnalyticsServiceTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="testpass123"
        )

        self.category = Category.objects.create(name="Sacs")
        self.product = Product.objects.create(
            name="Sac test",
            price=15000,
            stock=10,
            category=self.category
        )

        # Créer des commandes pour les tests
        self.order1 = Order.objects.create(
            user=self.user,
            status=OrderStatus.CONFIRMED,
            total=30000,
            shipping_address={},
            billing_address={}
        )

        self.order2 = Order.objects.create(
            user=self.user,
            status=OrderStatus.DELIVERED,
            total=45000,
            shipping_address={},
            billing_address={}
        )

    def test_kpi_calculation(self):
        end_date = timezone.now()
        start_date = end_date - timedelta(days=30)

        kpis = AnalyticsService.get_kpis(start_date, end_date)

        self.assertEqual(kpis.total_orders, 2)
        self.assertEqual(kpis.total_revenue, 75000)
        self.assertEqual(kpis.new_customers, 1)

    def test_empty_period(self):
        end_date = timezone.now() - timedelta(days=60)
        start_date = end_date - timedelta(days=30)

        kpis = AnalyticsService.get_kpis(start_date, end_date)

        self.assertEqual(kpis.total_orders, 0)
        self.assertEqual(kpis.total_revenue, 0)
        self.assertEqual(kpis.new_customers, 0)