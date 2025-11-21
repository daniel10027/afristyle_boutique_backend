from __future__ import annotations

from django.urls import path

from orders.api.views import OrderListView, OrderDetailView, CheckoutView

urlpatterns = [
    path("", OrderListView.as_view(), name="orders-list"),
    path("<int:pk>/", OrderDetailView.as_view(), name="orders-detail"),
    path("checkout/", CheckoutView.as_view(), name="orders-checkout"),
]
