from __future__ import annotations

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from catalog.models import Category, Product


class CatalogAPITests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(
            name="Sacs",
            slug="sacs",
        )
        self.product = Product.objects.create(
            name="Sac en pagne",
            slug="sac-en-pagne",
            description="Magnifique sac en pagne africain.",
            category=self.category,
            price="15000.00",
            stock=10,
            is_active=True,
        )

    def test_list_products(self):
        url = reverse("catalog-products-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data["results"]), 1)

    def test_retrieve_product(self):
        url = reverse("catalog-products-detail", kwargs={"slug": self.product.slug})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["slug"], self.product.slug)

    def test_filter_products_by_category(self):
        url = reverse("catalog-products-list")
        response = self.client.get(url, {"category": "sacs"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data["results"]), 1)

    def test_search_products(self):
        url = reverse("catalog-product-search")
        response = self.client.get(url, {"q": "pagne"})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data["results"]), 1)
