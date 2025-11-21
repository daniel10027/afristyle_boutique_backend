from __future__ import annotations

from celery import shared_task

from shipping.models import Shipment, ShipmentStatus


@shared_task
def update_shipment_status(tracking_code: str, new_status: str) -> None:
    """
    Met à jour le statut d'une livraison.
    Peut être appelé depuis un système externe (app livreur, etc.).
    """
    try:
        shipment = Shipment.objects.get(tracking_code=tracking_code)
    except Shipment.DoesNotExist:
        return

    if new_status not in ShipmentStatus.values:
        return

    shipment.status = new_status
    if new_status == ShipmentStatus.DELIVERED:
        shipment.mark_delivered()
    else:
        shipment.save(update_fields=["status"])


@shared_task
def auto_mark_old_shipments_as_delivered():
    """
    Exemple de tâche : marquer automatiquement comme livrées
    les livraisons en 'out_for_delivery' depuis plus de X heures.
    """
    # TODO : implémentation réelle si besoin
    return
