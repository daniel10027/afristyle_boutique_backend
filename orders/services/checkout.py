from __future__ import annotations

from decimal import Decimal
from typing import List, Dict, Any

from django.db import transaction

from catalog.models import Product
from orders.models import Order, OrderItem, OrderHistory, OrderStatus


class CheckoutError(Exception):
    pass


@transaction.atomic
def create_order(
    user,
    items: List[Dict[str, Any]],
    shipping_address: Dict[str, Any],
    billing_address: Dict[str, Any],
    guest_email: str | None = None,
) -> Order:
    """
    Crée une commande complète :

    items = [
        {"product_id": 1, "quantity": 2},
        {"product_id": 8, "quantity": 1},
    ]
    """

    if not items:
        raise CheckoutError("Le panier est vide.")

    # Création commande
    order = Order.objects.create(
        user=user,
        guest_email=guest_email if user is None else None,
        shipping_address=shipping_address,
        billing_address=billing_address,
        status=OrderStatus.PENDING,
    )

    total = Decimal("0.00")

    for entry in items:
        product_id = entry.get("product_id")
        quantity = entry.get("quantity", 1)

        try:
            product = Product.objects.get(pk=product_id, is_active=True)
        except Product.DoesNotExist:
            raise CheckoutError(f"Produit invalide : ID {product_id}")

        if product.stock < quantity:
            raise CheckoutError(f"Stock insuffisant pour {product.name}")

        unit_price = product.current_price
        subtotal = unit_price * quantity
        total += subtotal

        OrderItem.objects.create(
            order=order,
            product=product,
            quantity=quantity,
            unit_price=unit_price,
            subtotal=subtotal,
        )

        # Mise à jour du stock
        product.stock -= quantity
        product.save(update_fields=["stock"])

    order.total = total
    order.save()

    # Historique initial
    OrderHistory.objects.create(
        order=order,
        status=OrderStatus.PENDING,
        message="Commande créée et en attente de paiement.",
    )

    return order
