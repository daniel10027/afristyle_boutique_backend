from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import List, Dict, Any, Optional

from django.utils import timezone

from catalog.models import Product, Category
from marketing.models import Promotion, PromotionScope, Coupon


@dataclass
class CartItem:
    product_id: int
    category_id: int | None
    unit_price: Decimal
    quantity: int

    @property
    def subtotal(self) -> Decimal:
        return self.unit_price * self.quantity


def get_active_promotions() -> List[Promotion]:
    """
    Retourne les promotions actuellement actives.
    """
    now = timezone.now()
    return list(
        Promotion.objects.filter(
            is_active=True,
            start_at__lte=now,
            end_at__gte=now,
        ).order_by("-priority")
    )


def _apply_value_discount(
    base_amount: Decimal,
    percent: Optional[Decimal],
    fixed: Optional[Decimal],
    max_discount: Optional[Decimal] = None,
) -> Decimal:
    """
    Calcule un montant de remise à partir d'un pourcentage et/ou d'un montant fixe.
    """
    discount = Decimal("0.00")

    if percent:
        discount += (base_amount * (percent / Decimal("100"))).quantize(Decimal("0.01"))

    if fixed:
        discount += fixed

    if max_discount is not None:
        discount = min(discount, max_discount)

    if discount > base_amount:
        discount = base_amount

    return discount


def calculate_promotions_for_cart(
    cart_items: List[CartItem],
) -> Dict[str, Any]:
    """
    Calcule les réductions applicables au panier en fonction des promotions actives.

    Retourne un dict :
    {
        "discount_total": Decimal,
        "applied_promotions": [
            {"promotion_id": ..., "name": ..., "discount": Decimal},
            ...
        ]
    }

    Note : Ce service ne modifie pas la BDD, il ne fait que retourner les montants.
    """

    promotions = get_active_promotions()
    order_subtotal = sum((item.subtotal for item in cart_items), Decimal("0.00"))

    discount_total = Decimal("0.00")
    applied_promos: List[Dict[str, Any]] = []

    for promo in promotions:
        promo_discount = Decimal("0.00")

        if promo.scope == PromotionScope.PRODUCT:
            product_ids = set(promo.products.values_list("id", flat=True))
            for item in cart_items:
                if item.product_id in product_ids:
                    promo_discount += _apply_value_discount(
                        base_amount=item.subtotal,
                        percent=promo.discount_percent,
                        fixed=promo.discount_fixed_amount,
                        max_discount=promo.max_discount_amount,
                    )

        elif promo.scope == PromotionScope.CATEGORY:
            category_ids = set(promo.categories.values_list("id", flat=True))
            for item in cart_items:
                if item.category_id in category_ids:
                    promo_discount += _apply_value_discount(
                        base_amount=item.subtotal,
                        percent=promo.discount_percent,
                        fixed=promo.discount_fixed_amount,
                        max_discount=promo.max_discount_amount,
                    )

        elif promo.scope == PromotionScope.CART:
            if order_subtotal >= (promo.min_order_amount or Decimal("0.00")):
                promo_discount += _apply_value_discount(
                    base_amount=order_subtotal,
                    percent=promo.discount_percent,
                    fixed=promo.discount_fixed_amount,
                    max_discount=promo.max_discount_amount,
                )

        if promo_discount > 0:
            discount_total += promo_discount
            applied_promos.append(
                {
                    "promotion_id": promo.id,
                    "name": promo.name,
                    "scope": promo.scope,
                    "discount": promo_discount,
                }
            )

    return {
        "discount_total": discount_total,
        "applied_promotions": applied_promos,
        "order_subtotal": order_subtotal,
        "order_total_after_promotions": max(order_subtotal - discount_total, Decimal("0.00")),
    }


def validate_coupon(
    code: str,
    order_subtotal: Decimal,
) -> Dict[str, Any]:
    """
    Valide un coupon pour un montant de panier donné.

    Retourne :
    {
        "valid": bool,
        "reason": str | None,
        "discount": Decimal,
        "coupon": coupon_obj | None,
    }
    """
    try:
        coupon = Coupon.objects.get(code__iexact=code)
    except Coupon.DoesNotExist:
        return {"valid": False, "reason": "Coupon introuvable.", "discount": Decimal("0.00"), "coupon": None}

    if not coupon.is_currently_active:
        return {"valid": False, "reason": "Coupon expiré ou inactif.", "discount": Decimal("0.00"), "coupon": coupon}

    # Si le coupon est lié à une promotion avec min_order_amount
    promo = coupon.promotion
    min_amount = promo.min_order_amount if promo else Decimal("0.00")
    if order_subtotal < min_amount:
        return {
            "valid": False,
            "reason": f"Montant minimum pour ce coupon : {min_amount} XOF.",
            "discount": Decimal("0.00"),
            "coupon": coupon,
        }

    discount = _apply_value_discount(
        base_amount=order_subtotal,
        percent=coupon.discount_percent or (promo.discount_percent if promo else None),
        fixed=coupon.discount_fixed_amount or (promo.discount_fixed_amount if promo else None),
        max_discount=promo.max_discount_amount if promo else None,
    )

    return {
        "valid": discount > 0,
        "reason": None if discount > 0 else "Aucune remise applicable.",
        "discount": discount,
        "coupon": coupon,
    }
