from __future__ import annotations

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from catalog.api.views import CategoryViewSet, ProductViewSet, product_search_view

router = DefaultRouter()
router.register("categories", CategoryViewSet, basename="catalog-categories")
router.register("products", ProductViewSet, basename="catalog-products")

urlpatterns = [
    path("", include(router.urls)),
    path("search/", product_search_view, name="catalog-product-search"),
]
