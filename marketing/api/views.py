from __future__ import annotations

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.request import Request

from marketing.api.serializers import (
    PromotionSerializer,
    CouponSerializer,
    PromotionQuoteSerializer,
    CouponValidateSerializer,
)
from marketing.models import Promotion, Coupon
from marketing.services.promo import calculate_promotions_for_cart


class PromotionListView(generics.ListAPIView):
    """
    Liste des promotions actuellement actives.

    GET /api/marketing/promotions/
    """

    serializer_class = PromotionSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        from django.utils import timezone

        now = timezone.now()
        return Promotion.objects.filter(
            is_active=True,
            start_at__lte=now,
            end_at__gte=now,
        )


class CouponListView(generics.ListAPIView):
    """
    Liste des coupons (pour l'espace personnel, si besoin).
    Ici, on l'expose seulement aux utilisateurs staff si tu veux.
    """

    serializer_class = CouponSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        return Coupon.objects.all()


class PromotionQuoteView(generics.GenericAPIView):
    """
    Calcule les promotions applicables sur un panier.

    POST /api/marketing/promotions/quote/
    """

    serializer_class = PromotionQuoteSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request: Request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        cart_items = serializer.to_cart_items()
        result = calculate_promotions_for_cart(cart_items)

        return Response(
            {
                "order_subtotal": str(result["order_subtotal"]),
                "discount_total": str(result["discount_total"]),
                "order_total_after_promotions": str(result["order_total_after_promotions"]),
                "applied_promotions": [
                    {
                        "promotion_id": p["promotion_id"],
                        "name": p["name"],
                        "scope": p["scope"],
                        "discount": str(p["discount"]),
                    }
                    for p in result["applied_promotions"]
                ],
            },
            status=status.HTTP_200_OK,
        )


class CouponValidateView(generics.GenericAPIView):
    """
    Valide un code promo pour un montant de panier.

    POST /api/marketing/coupons/validate/
    """

    serializer_class = CouponValidateSerializer
    permission_classes = [permissions.AllowAny]

    def post(self, request: Request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        result = serializer.validated_data["_validation_result"]
        payload = {
            "valid": result["valid"],
            "reason": result["reason"],
            "discount": str(result["discount"]),
        }
        if result["coupon"]:
            payload["coupon"] = CouponSerializer(result["coupon"]).data

        status_code = status.HTTP_200_OK if result["valid"] else status.HTTP_400_BAD_REQUEST
        return Response(payload, status=status_code)
