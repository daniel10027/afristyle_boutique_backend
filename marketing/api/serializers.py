from __future__ import annotations

from decimal import Decimal

from rest_framework import serializers

from marketing.models import Promotion, Coupon
from marketing.services.promo import CartItem, calculate_promotions_for_cart, validate_coupon


class PromotionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Promotion
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "scope",
            "is_flash_sale",
            "start_at",
            "end_at",
        ]


class CouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = [
            "id",
            "code",
            "description",
            "is_active",
            "start_at",
            "end_at",
            "usage_limit_total",
            "usage_count",
        ]


class CartItemInputSerializer(serializers.Serializer):
    product_id = serializers.IntegerField()
    category_id = serializers.IntegerField(required=False, allow_null=True)
    unit_price = serializers.DecimalField(max_digits=10, decimal_places=2)
    quantity = serializers.IntegerField(min_value=1)


class PromotionQuoteSerializer(serializers.Serializer):
    """
    Sérialiseur d'entrée pour calculer les promotions d'un panier.

    Payload :
    {
        "items": [
            {"product_id": 1, "category_id": 2, "unit_price": "10000.00", "quantity": 2},
            ...
        ]
    }
    """

    items = CartItemInputSerializer(many=True)

    def to_cart_items(self) -> list[CartItem]:
        items = []
        for item in self.validated_data["items"]:
            items.append(
                CartItem(
                    product_id=item["product_id"],
                    category_id=item.get("category_id"),
                    unit_price=Decimal(str(item["unit_price"])),
                    quantity=item["quantity"],
                )
            )
        return items


class CouponValidateSerializer(serializers.Serializer):
    code = serializers.CharField()
    order_subtotal = serializers.DecimalField(max_digits=10, decimal_places=2)

    def validate(self, attrs):
        result = validate_coupon(
            code=attrs["code"],
            order_subtotal=attrs["order_subtotal"],
        )
        attrs["_validation_result"] = result
        return attrs
