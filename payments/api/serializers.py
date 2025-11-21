from __future__ import annotations

from rest_framework import serializers

from payments.models import Payment, PaymentProvider
from orders.models import Order


class PaymentSerializer(serializers.ModelSerializer):
    """
    Sérialiseur de lecture pour les paiements.
    """

    order_id = serializers.IntegerField(source="order.id", read_only=True)

    class Meta:
        model = Payment
        fields = [
            "id",
            "order_id",
            "provider",
            "amount",
            "currency",
            "status",
            "reference",
            "external_reference",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class PaymentInitSerializer(serializers.Serializer):
    """
    Sérialiseur d'initialisation d'un paiement.

    Utilisé pour démarrer un paiement sur une commande donnée.
    """

    order_id = serializers.IntegerField()
    provider = serializers.ChoiceField(choices=PaymentProvider.choices)

    def validate_order_id(self, value: int):
        try:
            order = Order.objects.get(id=value)
        except Order.DoesNotExist:
            raise serializers.ValidationError("Commande introuvable.")
        if order.total <= 0:
            raise serializers.ValidationError("Le montant de la commande est invalide.")
        return value
