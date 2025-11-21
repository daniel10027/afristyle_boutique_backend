from __future__ import annotations

from decimal import Decimal
from typing import Dict, Any

from django.db import transaction

from orders.models import Order
from shipping.models import DeliveryZone, ShippingMethod, Shipment, ShipmentStatus


class ShippingError(Exception):
    """Erreur métier pour les opérations de livraison."""


def estimate_distance_km(from_address: Dict[str, Any], to_address: Dict[str, Any]) -> float:
    """
    Estimation simple de distance en km.

    Pour l'instant, on renvoie une valeur fixe ou basée sur une règle simple.
    Tu pourras remplacer ça plus tard par un vrai calcul (Google Maps, OpenRouteService, etc.).
    """
    # TODO: implémenter un vrai calcul de distance si nécessaire.
    return 5.0  # 5 km par défaut pour le squelette


def calculate_shipping_fee(
    shipping_method: ShippingMethod,
    delivery_address: Dict[str, Any],
    store_address: Dict[str, Any] | None = None,
) -> Decimal:
    """
    Calcule les frais de livraison pour une méthode donnée.

    - base_fee
    - + fee_per_km * distance (future extension)
    """
    base_fee = shipping_method.base_fee or Decimal("0.00")

    if shipping_method.fee_per_km and store_address:
        distance_km = estimate_distance_km(store_address, delivery_address)
        variable_fee = shipping_method.fee_per_km * Decimal(str(distance_km))
    else:
        variable_fee = Decimal("0.00")

    return (base_fee + variable_fee).quantize(Decimal("0.01"))


@transaction.atomic
def create_shipment_for_order(
    order: Order,
    shipping_method: ShippingMethod,
    delivery_address: Dict[str, Any],
    store_address: Dict[str, Any] | None = None,
) -> Shipment:
    """
    Crée une livraison pour une commande.

    - calcule les frais
    - génère un tracking code
    - enregistre la livraison
    """
    if getattr(order, "shipment", None) is not None:
        raise ShippingError("Une livraison existe déjà pour cette commande.")

    shipping_fee = calculate_shipping_fee(
        shipping_method=shipping_method,
        delivery_address=delivery_address,
        store_address=store_address,
    )

    tracking_code = Shipment.generate_tracking_code(order)

    shipment = Shipment.objects.create(
        order=order,
        shipping_method=shipping_method,
        tracking_code=tracking_code,
        status=ShipmentStatus.PENDING,
        shipping_fee=shipping_fee,
        delivery_address=delivery_address,
    )

    return shipment
