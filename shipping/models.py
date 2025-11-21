from __future__ import annotations

from decimal import Decimal
from django.db import models  # Remplace gis_models
from django.utils.crypto import get_random_string
from django.utils import timezone

from orders.models import Order


class ShipmentStatus(models.TextChoices):
    PENDING = "pending", "En attente"
    PREPARING = "preparing", "Préparation"
    OUT_FOR_DELIVERY = "out_for_delivery", "En cours de livraison"
    DELIVERED = "delivered", "Livrée"
    CANCELLED = "cancelled", "Annulée"


class DeliveryZone(models.Model):
    name = models.CharField(
        max_length=255,
        help_text="Nom de la zone de livraison (ex: Cocody, Yopougon...).",
    )
    city = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Ville associée à cette zone (ex: Abidjan).",
    )
    base_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Frais de base pour une livraison dans cette zone.",
    )
    extra_fee_per_km = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Frais additionnel par kilomètre (pour calcul avancé).",
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Indique si la zone est active.",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Date de création de la zone.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Date de dernière mise à jour de la zone.",
    )

    class Meta:
        verbose_name = "Zone de livraison"
        verbose_name_plural = "Zones de livraison"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class ShippingMethod(models.Model):
    name = models.CharField(
        max_length=255,
        help_text="Nom de la méthode de livraison (ex: Standard, Express...).",
    )
    zone = models.ForeignKey(
        DeliveryZone,
        on_delete=models.SET_NULL,
        related_name="shipping_methods",
        blank=True,
        null=True,
        help_text="Zone de livraison associée (facultatif).",
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Description de la méthode de livraison.",
    )
    base_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Frais de base pour cette méthode de livraison.",
    )
    fee_per_km = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Frais par km (si applicable).",
    )
    estimated_delay_minutes = models.PositiveIntegerField(
        default=60,
        help_text="Délai estimé de livraison en minutes.",
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Indique si cette méthode est disponible.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Méthode de livraison"
        verbose_name_plural = "Méthodes de livraison"
        ordering = ["name"]

    def __str__(self) -> str:
        if self.zone:
            return f"{self.name} ({self.zone.name})"
        return self.name


class Shipment(models.Model):
    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        related_name="shipment",
        help_text="Commande associée à cette livraison.",
    )
    shipping_method = models.ForeignKey(
        ShippingMethod,
        on_delete=models.PROTECT,
        related_name="shipments",
        help_text="Méthode de livraison utilisée.",
    )
    tracking_code = models.CharField(
        max_length=50,
        unique=True,
        help_text="Code de suivi de la livraison.",
    )
    status = models.CharField(
        max_length=30,
        choices=ShipmentStatus.choices,
        default=ShipmentStatus.PENDING,
        help_text="Statut de la livraison.",
    )
    shipping_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Frais de livraison facturés pour cette commande.",
    )
    delivery_address = models.JSONField(
        default=dict,
        help_text="Adresse de livraison (snapshot) au moment de la création de la livraison.",
    )
    # Remplacez le PointField
    last_known_location = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Dernière position connue (lat,lon ou adresse).",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Date de création de la livraison.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Date de dernière mise à jour de la livraison.",
    )
    delivered_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Date de livraison effective.",
    )

    class Meta:
        verbose_name = "Livraison"
        verbose_name_plural = "Livraisons"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Livraison {self.tracking_code} - {self.get_status_display()}"

    def mark_delivered(self):
        self.status = ShipmentStatus.DELIVERED
        self.delivered_at = timezone.now()
        self.save(update_fields=["status", "delivered_at"])

    @staticmethod
    def generate_tracking_code(order: Order) -> str:
        suffix = get_random_string(6).upper()
        return f"SHIP-{order.id}-{suffix}"