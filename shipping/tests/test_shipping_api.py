from __future__ import annotations

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from orders.models import Order
from shipping.models import DeliveryZone, ShippingMethod, Shipment

User = get_user_model()


class ShippingAPITests(APITestCase):
    def setUp(self):
        self.zone = DeliveryZone.objects.create(
            name="Abidjan - Cocody",
            city="Abidjan",
            base_fee="1500.00",
        )
        self.method = ShippingMethod.objects.create(
            name="Livraison Standard",
            zone=self.zone,
            base_fee="1500.00",
            estimated_delay_minutes=90,
            is_active=True,
        )
        self.user = User.objects.create_user(
            username="testuser",
            email="test@example.com",
            password="StrongPass123!",
        )
        self.order = Order.objects.create(
            user=self.user,
            shipping_address={"city": "Abidjan", "district": "Cocody"},
            billing_address={"city": "Abidjan"},
            total="20000.00",
        )
        self.shipment = Shipment.objects.create(
            order=self.order,
            shipping_method=self.method,
            tracking_code="SHIP-TEST-123",
            shipping_fee="1500.00",
            delivery_address=self.order.shipping_address,
        )

    def test_list_shipping_methods(self):
        url = reverse("shipping-methods-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data["results"]), 1)

    def test_shipping_quote(self):
        url = reverse("shipping-quote")
        payload = {
            "shipping_method_id": self.method.id,
            "delivery_address": {
                "city": "Abidjan",
                "district": "Cocody",
                "street": "Angré 8ème tranche",
            },
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("shipping_fee", response.data)

    def test_list_shipments_requires_auth(self):
        url = reverse("shipping-shipments-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_list_shipments_authenticated(self):
        self.client.force_authenticate(user=self.user)
        url = reverse("shipping-shipments-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
