from __future__ import annotations

from decimal import Decimal

from django.conf import settings
from django.db import models
from django.utils import timezone
from django.utils.text import slugify

from catalog.models import Product, Category
from core.utils import unique_slugify


class PromotionScope(models.TextChoices):
    PRODUCT = "product", "Produit"
    CATEGORY = "category", "Catégorie"
    CART = "cart", "Panier"

class Promotion(models.Model):
    """
    Promotion générique.

    Permet de couvrir :
    - promos par produit
    - promos par catégorie
    - promos sur le panier complet
    - offres flash (is_flash_sale = True)

    Règles de calcul (simplifiées pour l'instant) :
    - discount_percent : % de réduction sur la base éligible
    - discount_fixed_amount : montant fixe de réduction
    - min_order_amount : minimum panier pour que la promo s'applique (scope=CART)
    """

    name = models.CharField(
        max_length=255,
        help_text="Nom de la promotion (ex: Soldes de Noël, Flash Friday...).",
    )
    slug = models.SlugField(
        max_length=255,
        unique=True,
        help_text="Slug SEO de la promotion.",
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Description de la promotion.",
    )
    scope = models.CharField(
        max_length=20,
        choices=PromotionScope.choices,
        help_text="Portée de la promotion : produit, catégorie ou panier.",
    )

    products = models.ManyToManyField(
        Product,
        related_name="promotions",
        blank=True,
        help_text="Produits concernés (scope=product).",
    )
    categories = models.ManyToManyField(
        Category,
        related_name="promotions",
        blank=True,
        help_text="Catégories concernées (scope=category).",
    )

    discount_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Pourcentage de réduction (ex: 10.00 = 10%).",
    )
    discount_fixed_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Montant fixe de réduction (en XOF).",
    )

    min_order_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Montant minimum du panier pour appliquer la promo (scope=CART).",
    )
    max_discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Plafond de réduction (facultatif).",
    )

    is_flash_sale = models.BooleanField(
        default=False,
        help_text="Indique s'il s'agit d'une offre flash.",
    )
    priority = models.PositiveIntegerField(
        default=1,
        help_text="Priorité de la promotion (plus élevé = appliqué en premier).",
    )

    start_at = models.DateTimeField(
        help_text="Date de début de la promotion.",
    )
    end_at = models.DateTimeField(
        help_text="Date de fin de la promotion.",
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Indique si la promotion est active.",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Promotion"
        verbose_name_plural = "Promotions"
        ordering = ["-priority", "-start_at"]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        """
        Génération du slug via l'utilitaire global unique_slugify,
        pour garder un comportement homogène dans tout le projet.
        """
        if not self.slug:
            unique_slugify(self, self.name, slug_field_name="slug")
        super().save(*args, **kwargs)

    @property
    def is_currently_active(self) -> bool:
        now = timezone.now()
        return (
            self.is_active
            and self.start_at <= now <= self.end_at
        )

class Coupon(models.Model):
    """Modèle Coupon manquant"""
    code = models.CharField(max_length=50, unique=True)
    promotion = models.ForeignKey(
        Promotion,
        on_delete=models.CASCADE,
        related_name='coupons',
        null=True,
        blank=True
    )
    description = models.TextField(blank=True, null=True)

    discount_percent = models.DecimalField(
        max_digits=5, decimal_places=2, null=True, blank=True
    )
    discount_fixed_amount = models.DecimalField(
        max_digits=10, decimal_places=2, null=True, blank=True
    )

    usage_limit_total = models.PositiveIntegerField(default=1)
    usage_count = models.PositiveIntegerField(default=0)
    usage_limit_per_user = models.PositiveIntegerField(default=1)

    start_at = models.DateTimeField()
    end_at = models.DateTimeField()
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Coupon"
        verbose_name_plural = "Coupons"
        ordering = ["-created_at"]

    def __str__(self):
        return self.code

    @property
    def is_currently_active(self):
        now = timezone.now()
        return (
                self.is_active
                and self.start_at <= now <= self.end_at
                and self.usage_count < self.usage_limit_total
        )


class AbandonedCart(models.Model):
    """Modèle Panier Abandonné manquant"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        null=True,
        blank=True
    )
    email = models.EmailField(null=True, blank=True)
    session_key = models.CharField(max_length=255, null=True, blank=True)
    items = models.JSONField(default=list)  # Stocke les items du panier

    last_activity_at = models.DateTimeField(auto_now=True)
    last_reminder_at = models.DateTimeField(null=True, blank=True)
    reminder_count = models.PositiveIntegerField(default=0)
    resolved = models.BooleanField(default=False)  # Si l'utilisateur a finalisé

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Panier abandonné"
        verbose_name_plural = "Paniers abandonnés"
        ordering = ["-last_activity_at"]

    def __str__(self):
        identifier = self.user.username if self.user else self.email or self.session_key
        return f"Panier abandonné - {identifier}"