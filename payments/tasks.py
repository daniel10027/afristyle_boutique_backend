from __future__ import annotations
from celery import shared_task
from django.utils import timezone
from datetime import timedelta

from payments.models import Payment, PaymentStatus


@shared_task
def check_payment_status(payment_id: int) -> None:
    """
    Tâche asynchrone pour vérifier le statut d'un paiement
    (utile pour les providers qui fonctionnent en mode polling).
    """
    try:
        payment = Payment.objects.get(id=payment_id)
    except Payment.DoesNotExist:
        return

    # TODO: appeler la gateway pour vérifier le statut en temps réel.
    # Pour l'instant on ne fait rien (squelette).
    return


@shared_task
def send_payment_confirmation_email(payment_id: int) -> None:
    """
    Envoie un email après un paiement réussi.
    (sera connecté à notifications.services.email plus tard).
    """
    try:
        payment = Payment.objects.get(id=payment_id)
    except Payment.DoesNotExist:
        return

    if payment.status != PaymentStatus.SUCCESS:
        return

    # TODO: implémenter l'envoi réel via notifications.services.email
    return


@shared_task
def reconcile_pending_payments():
    """
    Tâche périodique pour vérifier les paiements 'initiated/pending'
    trop anciens et les marquer en échoués (fallback de sécurité).
    """
    cutoff = timezone.now() - timedelta(hours=2)
    qs = Payment.objects.filter(
        status__in=[PaymentStatus.PENDING, PaymentStatus.INITIATED],
        created_at__lte=cutoff,
    )
    for p in qs:
        # TODO : idéalement appeler la gateway (Wave/OM/MTN) pour statut réel
        p.status = PaymentStatus.FAILED
        p.save(update_fields=["status"])
