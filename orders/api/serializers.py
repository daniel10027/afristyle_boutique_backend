from __future__ import annotations

from rest_framework import serializers

from users.api.serializers import UserSerializer
from catalog.api.serializers import ProductListSerializer
from orders.models import Order, OrderItem, OrderHistory


class OrderItemSerializer(serializers.ModelSerializer):
    product = ProductListSerializer(read_only=True)

    class Meta:
        model = OrderItem
        fields = [
            "id",
            "product",
            "quantity",
            "unit_price",
            "subtotal",
        ]


class OrderHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderHistory
        fields = ["status", "message", "created_at"]


class OrderSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)
    items = OrderItemSerializer(many=True, read_only=True)
    history = OrderHistorySerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "user",
            "guest_email",
            "status",
            "total",
            "shipping_address",
            "billing_address",
            "tracking_number",
            "payment_data",
            "items",
            "history",
            "created_at",
        ]
        read_only_fields = ("id", "created_at", "history", "items")
