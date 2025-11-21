from __future__ import annotations

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from catalog.models import Category, Product
from orders.models import Order
from payments.models import Payment, PaymentProvider

User = get_user_model()


class PaymentsAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="StrongPass123!",
        )
        self.category = Category.objects.create(name="Sacs", slug="sacs")
        self.product = Product.objects.create(
            name="Sac test",
            slug="sac-test",
            description="Sac en pagne",
            category=self.category,
            price="10000.00",
            stock=5,
        )
        self.order = Order.objects.create(
            user=self.user,
            shipping_address={"city": "Abidjan"},
            billing_address={"city": "Abidjan"},
            total="20000.00",
        )

    def test_init_payment(self):
        url = reverse("payments-init")
        payload = {
            "order_id": self.order.id,
            "provider": PaymentProvider.ORANGE_MONEY,
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(Payment.objects.count(), 1)
        payment = Payment.objects.first()
        self.assertEqual(str(payment.provider), PaymentProvider.ORANGE_MONEY)

    def test_list_payments_requires_auth(self):
        url = reverse("payments-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_list_payments_authenticated(self):
        Payment.objects.create(
            order=self.order,
            provider=PaymentProvider.ORANGE_MONEY,
            amount=self.order.total,
            currency="XOF",
            reference="PAY-TEST-REF",
        )
        self.client.force_authenticate(user=self.user)
        url = reverse("payments-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
