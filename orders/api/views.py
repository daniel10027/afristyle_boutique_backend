from __future__ import annotations

from rest_framework import generics, permissions, status
from rest_framework.response import Response

from orders.api.serializers import OrderSerializer
from orders.models import Order
from orders.services.checkout import create_order, CheckoutError


class OrderListView(generics.ListAPIView):
    """
    Liste des commandes de l'utilisateur connecté.
    """

    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).order_by("-created_at")


class OrderDetailView(generics.RetrieveAPIView):
    """
    Détail d'une commande.
    """

    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user)


class CheckoutView(generics.GenericAPIView):
    """
    Endpoint de checkout pour créer une commande.

    POST /api/orders/checkout/
    """

    permission_classes = [permissions.AllowAny]

    def post(self, request, *args, **kwargs):
        items = request.data.get("items", [])
        shipping_address = request.data.get("shipping_address")
        billing_address = request.data.get("billing_address")
        guest_email = request.data.get("guest_email")

        try:
            order = create_order(
                user=request.user if request.user.is_authenticated else None,
                items=items,
                shipping_address=shipping_address,
                billing_address=billing_address,
                guest_email=guest_email,
            )
        except CheckoutError as e:
            return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)
