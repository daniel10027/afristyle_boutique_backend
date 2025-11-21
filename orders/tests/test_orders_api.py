from __future__ import annotations

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from catalog.models import Category, Product
from orders.models import Order

User = get_user_model()


class OrdersAPITests(APITestCase):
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
            price="20000.00",
            stock=5,
        )

    def test_checkout(self):
        url = reverse("orders-checkout")
        payload = {
            "items": [{"product_id": self.product.id, "quantity": 2}],
            "shipping_address": {"city": "Abidjan"},
            "billing_address": {"city": "Abidjan"},
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Order.objects.count(), 1)
        order = Order.objects.first()
        self.assertEqual(order.total, 40000)

    def test_order_list_requires_auth(self):
        url = reverse("orders-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_user_order_list(self):
        self.client.force_authenticate(user=self.user)
        order = Order.objects.create(user=self.user, shipping_address={}, billing_address={})
        url = reverse("orders-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
