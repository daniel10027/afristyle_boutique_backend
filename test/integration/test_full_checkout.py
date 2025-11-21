from django.test import TestCase
from django.contrib.auth import get_user_model
from catalog.models import Product, Category
from orders.services.checkout import create_order
from payments.services.gateways import get_gateway

User = get_user_model()


class FullCheckoutIntegrationTest(TestCase):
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

    def test_complete_checkout_flow(self):
        # 1. Création de commande
        order = create_order(
            user=self.user,
            items=[{"product_id": self.product.id, "quantity": 2}],
            shipping_address={"city": "Abidjan", "address": "Rue test"},
            billing_address={"city": "Abidjan", "address": "Rue test"}
        )

        self.assertEqual(order.total, 30000)
        self.assertEqual(order.items.count(), 1)

        # 2. Initiation paiement
        gateway = get_gateway("orange_money")
        payment_result = gateway.initiate_payment(order, order.payment)

        self.assertIsNotNone(payment_result)
        self.assertIn("instructions", payment_result)