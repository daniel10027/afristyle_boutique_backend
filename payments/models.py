from __future__ import annotations

from django.db import models
from django.utils import timezone

from orders.models import Order


class PaymentStatus(models.TextChoices):
    PENDING = "pending", "En attente"
    INITIATED = "initiated", "Initiée"
    SUCCESS = "success", "Réussie"
    FAILED = "failed", "Échouée"
    CANCELLED = "cancelled", "Annulée"
    REFUNDED = "refunded", "Remboursée"


class PaymentProvider(models.TextChoices):
    ORANGE_MONEY = "orange_money", "Orange Money"
    MTN_MOBILE_MONEY = "mtn_mobile_money", "MTN Mobile Money"
    WAVE = "wave", "Wave"
    CARD = "card", "Carte bancaire"
    CASH_ON_DELIVERY = "cash_on_delivery", "Paiement à la livraison"


class Payment(models.Model):
    """
    Paiement lié à une commande.

    - provider : OM, MTN, Wave, Carte, Cash
    - status : pending, success, failed, etc.
    - reference : ref interne AfriStyle
    - external_reference : ref retournée par le provider
    - raw_response : payload brut du provider (pour debug / audit)
    """

    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        related_name="payment",
        help_text="Commande associée à ce paiement.",
    )
    provider = models.CharField(
        max_length=50,
        choices=PaymentProvider.choices,
        help_text="Fournisseur de paiement utilisé.",
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Montant payé (TTC).",
    )
    currency = models.CharField(
        max_length=10,
        default="XOF",
        help_text="Devise du paiement (ex: XOF).",
    )
    status = models.CharField(
        max_length=20,
        choices=PaymentStatus.choices,
        default=PaymentStatus.PENDING,
        help_text="Statut actuel du paiement.",
    )
    reference = models.CharField(
        max_length=100,
        unique=True,
        help_text="Référence interne du paiement (AfriStyle).",
    )
    external_reference = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Référence du paiement côté provider (Wave/OM/MTN/etc.).",
    )
    raw_response = models.JSONField(
        default=dict,
        blank=True,
        help_text="Données brutes de réponse du fournisseur de paiement.",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Date de création du paiement.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Date de dernière mise à jour du paiement.",
    )

    class Meta:
        verbose_name = "Paiement"
        verbose_name_plural = "Paiements"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Paiement {self.reference} - {self.get_status_display()}"