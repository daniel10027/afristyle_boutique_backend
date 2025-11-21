from __future__ import annotations

from decimal import Decimal

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from catalog.models import Category, Product
from marketing.models import Promotion, PromotionScope, Coupon


class MarketingAPITests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(
            name="Sacs",
            slug="sacs",
        )
        self.product = Product.objects.create(
            name="Sac promo",
            slug="sac-promo",
            description="Sac en promo",
            category=self.category,
            price="10000.00",
            stock=10,
            is_active=True,
        )
        now = timezone.now()
        self.promo = Promotion.objects.create(
            name="Promo Sacs -10%",
            scope=PromotionScope.CATEGORY,
            discount_percent=Decimal("10.0"),
            start_at=now - timezone.timedelta(days=1),
            end_at=now + timezone.timedelta(days=1),
            is_active=True,
        )
        self.promo.categories.add(self.category)

        self.coupon = Coupon.objects.create(
            code="WELCOME10",
            promotion=self.promo,
            discount_percent=Decimal("10.0"),
            is_active=True,
            start_at=now - timezone.timedelta(days=1),
            end_at=now + timezone.timedelta(days=1),
        )

    def test_list_promotions(self):
        url = reverse("marketing-promotions-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data["results"]), 1)

    def test_promotion_quote(self):
        url = reverse("marketing-promotions-quote")
        payload = {
            "items": [
                {
                    "product_id": self.product.id,
                    "category_id": self.category.id,
                    "unit_price": "10000.00",
                    "quantity": 2,
                }
            ]
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["order_subtotal"], "20000.00")
        # 10% de 20000 = 2000
        self.assertEqual(response.data["discount_total"], "2000.00")

    def test_coupon_validate(self):
        url = reverse("marketing-coupons-validate")
        payload = {
            "code": "WELCOME10",
            "order_subtotal": "20000.00",
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["valid"])
        self.assertEqual(response.data["discount"], "2000.00")
