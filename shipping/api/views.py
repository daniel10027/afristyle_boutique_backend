from __future__ import annotations

from rest_framework import viewsets, mixins, permissions, generics, status
from rest_framework.response import Response
from rest_framework.request import Request

from shipping.api.serializers import (
    DeliveryZoneSerializer,
    ShippingMethodSerializer,
    ShipmentSerializer,
    ShippingQuoteSerializer,
)
from shipping.models import DeliveryZone, ShippingMethod, Shipment
from shipping.services.shipping import calculate_shipping_fee

from rest_framework.decorators import action

from shipping.api.serializers import ShipmentLocationUpdateSerializer


class DeliveryZoneViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """
    Liste des zones de livraison actives.

    GET /api/shipping/zones/
    """

    queryset = DeliveryZone.objects.filter(is_active=True)
    serializer_class = DeliveryZoneSerializer
    permission_classes = [permissions.AllowAny]


class ShippingMethodViewSet(mixins.ListModelMixin, viewsets.GenericViewSet):
    """
    Liste des méthodes de livraison actives.

    GET /api/shipping/methods/
    """

    queryset = ShippingMethod.objects.select_related("zone").filter(is_active=True)
    serializer_class = ShippingMethodSerializer
    permission_classes = [permissions.AllowAny]


class ShipmentViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    """
    Liste et détail des livraisons pour l'utilisateur connecté.

    /api/shipping/shipments/
    /api/shipping/shipments/{id}/
    """

    serializer_class = ShipmentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # Filtre par commandes de l'utilisateur connecté
        return Shipment.objects.select_related("order", "shipping_method").filter(
            order__user=self.request.user
        )

    @action(detail=True, methods=["post"], url_path="update-location", permission_classes=[permissions.IsAuthenticated])
    def update_location(self, request, pk=None):
        """
        Mis à jour par le livreur (ou le back-office) pour suivre la livraison.
        """
        shipment = self.get_object()
        serializer = ShipmentLocationUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        lat = serializer.validated_data["latitude"]
        lon = serializer.validated_data["longitude"]

        # Stocker les coordonnées sous forme de chaîne au lieu de Point
        shipment.last_known_location = f"{lat},{lon}"
        shipment.save(update_fields=["last_known_location"])
        return Response({"status": "ok"})


class ShippingQuoteView(generics.GenericAPIView):
    """
    Endpoint pour calculer un devis de livraison.

    POST /api/shipping/quote/

    Payload :
    {
        "shipping_method_id": 1,
        "delivery_address": {
            "city": "Abidjan",
            "district": "Cocody",
            "street": "Angré 8ème Tranche"
        }
    }
    """

    serializer_class = ShippingQuoteSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request: Request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        shipping_method_id = serializer.validated_data["shipping_method_id"]
        delivery_address = serializer.validated_data["delivery_address"]

        method = ShippingMethod.objects.get(id=shipping_method_id, is_active=True)

        # Adresse du store : pour l'instant on met un placeholder (à configurer plus tard)
        store_address = {
            "city": "Abidjan",
            "district": "Plateau",
            "street": "Rue du Commerce",
        }

        fee = calculate_shipping_fee(
            shipping_method=method,
            delivery_address=delivery_address,
            store_address=store_address,
        )

        return Response(
            {
                "shipping_method": ShippingMethodSerializer(method).data,
                "delivery_address": delivery_address,
                "shipping_fee": str(fee),
            },
            status=status.HTTP_200_OK,
        )