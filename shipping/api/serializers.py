from __future__ import annotations

from rest_framework import serializers

from shipping.models import DeliveryZone, ShippingMethod, Shipment


class DeliveryZoneSerializer(serializers.ModelSerializer):
    class Meta:
        model = DeliveryZone
        fields = [
            "id",
            "name",
            "city",
            "base_fee",
            "extra_fee_per_km",
            "is_active",
        ]


class ShippingMethodSerializer(serializers.ModelSerializer):
    zone = DeliveryZoneSerializer(read_only=True)

    class Meta:
        model = ShippingMethod
        fields = [
            "id",
            "name",
            "zone",
            "description",
            "base_fee",
            "fee_per_km",
            "estimated_delay_minutes",
            "is_active",
        ]


class ShipmentSerializer(serializers.ModelSerializer):
    shipping_method = ShippingMethodSerializer(read_only=True)
    order_id = serializers.IntegerField(source="order.id", read_only=True)

    class Meta:
        model = Shipment
        fields = [
            "id",
            "order_id",
            "shipping_method",
            "tracking_code",
            "status",
            "shipping_fee",
            "delivery_address",
            "last_known_location",  # Maintenant c'est un CharField
            "created_at",
            "updated_at",
            "delivered_at",
        ]


class ShippingQuoteSerializer(serializers.Serializer):
    """
    Sérialiseur pour calculer un devis de livraison.

    Entrée :
    - shipping_method_id
    - delivery_address (JSON simplifié)
    """

    shipping_method_id = serializers.IntegerField()
    delivery_address = serializers.DictField(child=serializers.CharField(), allow_empty=False)

    def validate_shipping_method_id(self, value: int):
        from shipping.models import ShippingMethod

        try:
            method = ShippingMethod.objects.get(id=value, is_active=True)
        except ShippingMethod.DoesNotExist:
            raise serializers.ValidationError("Méthode de livraison invalide.")
        return value


class ShipmentLocationUpdateSerializer(serializers.Serializer):
    latitude = serializers.FloatField()
    longitude = serializers.FloatField()