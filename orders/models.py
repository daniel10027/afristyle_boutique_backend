from __future__ import annotations

from django.conf import settings
from django.db import models
from django.utils import timezone

from catalog.models import Product


class OrderStatus(models.TextChoices):
    PENDING = "pending", "En attente"
    CONFIRMED = "confirmed", "Confirmée"
    PROCESSING = "processing", "Traitement"
    SHIPPED = "shipped", "Expédiée"
    DELIVERED = "delivered", "Livrée"
    CANCELLED = "cancelled", "Annulée"


class Order(models.Model):
    """
    Modèle principal pour les commandes.

    - user : utilisateur connecté (optionnel pour guest checkout)
    - guest_email : email pour la commande invitée
    - status : statut de la commande
    - shipping_address : JSON
    - billing_address : JSON
    - total : montant total de la commande
    - tracking_number : code de suivi (généré plus tard)
    - payment_data : données JSON du paiement (Wave, OM, MTN, etc.)
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="orders",
        null=True,
        blank=True,
        help_text="Utilisateur ayant passé la commande (ou guest checkout).",
    )
    guest_email = models.EmailField(
        blank=True,
        null=True,
        help_text="Email pour les commandes en invité.",
    )
    status = models.CharField(
        max_length=20,
        choices=OrderStatus.choices,
        default=OrderStatus.PENDING,
        help_text="Statut actuel de la commande.",
    )
    total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Montant total TTC de la commande.",
    )
    shipping_address = models.JSONField(
        default=dict,
        help_text="Adresse de livraison au format JSON.",
    )
    billing_address = models.JSONField(
        default=dict,
        help_text="Adresse de facturation au format JSON.",
    )
    tracking_number = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Numéro de suivi de la commande.",
    )
    payment_data = models.JSONField(
        default=dict,
        help_text="Données du paiement (Wave, OM, MTN, cartes...).",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Date de création de la commande.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Date de dernière mise à jour.",
    )

    class Meta:
        verbose_name = "Commande"
        verbose_name_plural = "Commandes"
        ordering = ["-created_at"]

    def __str__(self):
        ref = self.tracking_number or f"CMD-{self.id}"
        return f"Commande {ref}"

    @property
    def is_paid(self):
        return self.payment_data.get("status") == "success"

    @property
    def items_count(self):
        return self.items.count()


class OrderItem(models.Model):
    """
    Article d'une commande.

    - produit
    - quantité
    - prix unitaire au moment de la commande
    """

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        help_text="Commande associée.",
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        related_name="order_items",
        help_text="Produit associé.",
    )
    quantity = models.PositiveIntegerField(
        default=1,
        help_text="Quantité du produit.",
    )
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Prix unitaire au moment de l'achat (copié depuis Product).",
    )
    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Sous-total pour cette ligne.",
    )

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"


class OrderHistory(models.Model):
    """
    Historique des actions d'une commande.

    Exemples :
    - statut changé
    - paiement validé
    - expédition
    - livraison
    """

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="history",
    )
    status = models.CharField(
        max_length=20,
        choices=OrderStatus.choices,
    )
    message = models.CharField(
        max_length=255,
        help_text="Description de l'action (ex: 'Commande confirmée').",
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Historique de commande"
        verbose_name_plural = "Historiques de commande"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.order} : {self.status}"
