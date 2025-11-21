from __future__ import annotations

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from shipping.api.views import (
    DeliveryZoneViewSet,
    ShippingMethodViewSet,
    ShipmentViewSet,
    ShippingQuoteView,
)

router = DefaultRouter()
router.register("zones", DeliveryZoneViewSet, basename="shipping-zones")
router.register("methods", ShippingMethodViewSet, basename="shipping-methods")
router.register("shipments", ShipmentViewSet, basename="shipping-shipments")

urlpatterns = [
    path("", include(router.urls)),
    path("quote/", ShippingQuoteView.as_view(), name="shipping-quote"),
]
