from __future__ import annotations

from datetime import timedelta

from celery import shared_task
from django.db import models
from django.utils import timezone

from marketing.models import AbandonedCart


@shared_task
def send_abandoned_cart_reminders() -> None:
    """
    Envoie des emails de relance pour les paniers abandonnés.

    Logique simplifiée :
    - on cible les paniers non résolus
    - dernière activité > 1h
    - dernière relance soit None soit il y a plus de 24h
    """

    now = timezone.now()
    one_hour_ago = now - timedelta(hours=1)
    one_day_ago = now - timedelta(days=1)

    carts = AbandonedCart.objects.filter(
        resolved=False,
        last_activity_at__lte=one_hour_ago,
    ).filter(
        models.Q(last_reminder_at__isnull=True) | models.Q(last_reminder_at__lte=one_day_ago)
    )

    for cart in carts:
        # TODO: implémenter l'envoi réel via notifications (email_marketing service)
        # ex: notifications.services.email.send_abandoned_cart_email(cart)
        cart.last_reminder_at = now
        cart.reminder_count += 1
        cart.save(update_fields=["last_reminder_at", "reminder_count"])
