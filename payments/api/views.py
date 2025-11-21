from __future__ import annotations

import hmac
import hashlib

from django.conf import settings
from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from rest_framework.request import Request

from payments.api.serializers import PaymentSerializer, PaymentInitSerializer
from payments.models import Payment, PaymentStatus, PaymentProvider
from payments.services.gateways import (
    get_gateway,
    generate_payment_reference,
)
from payments.services.callbacks import (
    handle_orange_money_callback,
    handle_mtn_mobile_money_callback,
    handle_wave_callback,
    handle_card_callback,
    handle_cash_on_delivery_update,
)
from orders.models import Order

def _check_provider_signature(request: Request) -> bool:
    """
    Vérification basique de la signature des webhooks de paiement.

    En prod :
    - Configurer PAYMENT_WEBHOOK_SECRET dans les settings.
    - Le provider doit envoyer une signature HMAC dans un header
      (ex: X-PAYMENT-SIGNATURE).
    """
    secret = getattr(settings, "PAYMENT_WEBHOOK_SECRET", None)
    # Si aucun secret défini, on accepte tout (utile en dev)
    if not secret:
        return True

    received = request.headers.get("X-PAYMENT-SIGNATURE")
    if not received:
        return False

    computed = hmac.new(
        key=secret.encode("utf-8"),
        msg=request.body,
        digestmod=hashlib.sha256,
    ).hexdigest()

    return hmac.compare_digest(received, computed)

class PaymentListView(generics.ListAPIView):
    """
    Liste des paiements de l'utilisateur connecté.

    GET /api/payments/
    """

    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Payment.objects.filter(order__user=self.request.user).order_by("-created_at")

class PaymentDetailView(generics.RetrieveAPIView):
    """
    Détail d'un paiement.

    GET /api/payments/{id}/
    """

    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Payment.objects.filter(order__user=self.request.user)

class PaymentInitView(generics.GenericAPIView):
    """
    Démarre un paiement pour une commande donnée.

    POST /api/payments/init/

    Payload :
    {
        "order_id": 123,
        "provider": "orange_money" | "mtn_mobile_money" | "wave" | "card" | "cash_on_delivery"
    }
    """

    serializer_class = PaymentInitSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request: Request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        order_id = serializer.validated_data["order_id"]
        provider = serializer.validated_data["provider"]

        order = get_object_or_404(Order, id=order_id)

        # Si l'utilisateur est authentifié et que la commande est liée à un autre user,
        # on refuse l'initiation du paiement.
        if request.user.is_authenticated and order.user_id and order.user_id != request.user.id:
            return Response(
                {"detail": "Vous ne pouvez pas initier un paiement pour cette commande."},
                status=status.HTTP_403_FORBIDDEN,
            )

        # Si un paiement existe déjà pour cette commande, on le réutilise s'il est encore en cours.
        payment, created = Payment.objects.get_or_create(
            order=order,
            defaults={
                "provider": provider,
                "amount": order.total,
                "currency": "XOF",
                "status": PaymentStatus.PENDING,
                "reference": generate_payment_reference(order),
            },
        )

        # Si le paiement existe déjà mais qu'il est finalisé, on bloque.
        if not created and payment.status not in [
            PaymentStatus.PENDING,
            PaymentStatus.INITIATED,
        ]:
            return Response(
                {"detail": "Le paiement de cette commande a déjà été traité."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # On met à jour le provider et le montant (au cas où la commande ait changé entre temps).
        payment.provider = provider
        payment.amount = order.total
        payment.save(update_fields=["provider", "amount", "updated_at"])

        gateway = get_gateway(provider)
        init_result = gateway.initiate_payment(order, payment)

        data = {
            "payment": PaymentSerializer(payment).data,
            "redirect_url": init_result.redirect_url,
            "instructions": init_result.instructions,
            "provider_payload": init_result.provider_payload,
        }
        return Response(data, status=status.HTTP_200_OK)

# ==========================
#  CALLBACKS PROVIDERS (WEBHOOKS)
# ==========================


@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def orange_money_callback_view(request: Request):
    if not _check_provider_signature(request):
        return Response({"detail": "Signature invalide"}, status=status.HTTP_403_FORBIDDEN)

    try:
        payment = handle_orange_money_callback(request.data)
    except ValueError as e:
        return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(PaymentSerializer(payment).data)

@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def mtn_mobile_money_callback_view(request: Request):
    if not _check_provider_signature(request):
        return Response({"detail": "Signature invalide"}, status=status.HTTP_403_FORBIDDEN)

    try:
        payment = handle_mtn_mobile_money_callback(request.data)
    except ValueError as e:
        return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(PaymentSerializer(payment).data)

@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def wave_callback_view(request: Request):
    if not _check_provider_signature(request):
        return Response({"detail": "Signature invalide"}, status=status.HTTP_403_FORBIDDEN)

    try:
        payment = handle_wave_callback(request.data)
    except ValueError as e:
        return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(PaymentSerializer(payment).data)

@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def card_callback_view(request: Request):
    if not _check_provider_signature(request):
        return Response({"detail": "Signature invalide"}, status=status.HTTP_403_FORBIDDEN)

    try:
        payment = handle_card_callback(request.data)
    except ValueError as e:
        return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(PaymentSerializer(payment).data)

@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def cash_on_delivery_update_view(request: Request):
    if not _check_provider_signature(request):
        return Response({"detail": "Signature invalide"}, status=status.HTTP_403_FORBIDDEN)

    try:
        payment = handle_cash_on_delivery_update(request.data)
    except ValueError as e:
        return Response({"detail": str(e)}, status=status.HTTP_400_BAD_REQUEST)
    return Response(PaymentSerializer(payment).data)
