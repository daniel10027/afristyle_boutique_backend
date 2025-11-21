from __future__ import annotations

from django.db import models
from django.utils import timezone
from django.utils.text import slugify


class Category(models.Model):
    """
    Catégorie de produits (ex : Sacs, Bijoux, Chaussures...).

    - parent : permet de gérer des sous-catégories
    - image : illustration de la catégorie
    - is_active : permet d'activer/désactiver une catégorie
    """

    name = models.CharField(
        max_length=255,
        unique=True,
        help_text="Nom de la catégorie (ex: Sacs, Bijoux, Chaussures...).",
    )
    slug = models.SlugField(
        max_length=255,
        unique=True,
        help_text="Slug SEO pour la catégorie (utilisé dans les URLs).",
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Description de la catégorie.",
    )
    parent = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        related_name="children",
        blank=True,
        null=True,
        help_text="Catégorie parente (pour les sous-catégories).",
    )
    image = models.ImageField(
        upload_to="categories/",
        blank=True,
        null=True,
        help_text="Image illustrative de la catégorie.",
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Indique si la catégorie est active et visible sur le site.",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Date et heure de création de la catégorie.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Date et heure de dernière modification de la catégorie.",
    )

    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class ProductImage(models.Model):
    """
    Image d'un produit.

    Permet de gérer plusieurs images par produit, avec un ordre d'affichage.
    """

    image = models.ImageField(
        upload_to="products/images/",
        help_text="Fichier image du produit.",
    )
    alt_text = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Texte alternatif pour l'image (SEO & accessibilité).",
    )
    is_main = models.BooleanField(
        default=False,
        help_text="Indique si cette image est l'image principale du produit.",
    )
    display_order = models.PositiveIntegerField(
        default=0,
        help_text="Ordre d'affichage de l'image (0 = en premier).",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Date de création de l'entrée image.",
    )

    class Meta:
        verbose_name = "Image produit"
        verbose_name_plural = "Images produit"
        ordering = ["display_order", "id"]

    def __str__(self) -> str:
        return f"Image #{self.id} - {'principale' if self.is_main else 'secondaire'}"


class Product(models.Model):
    """
    Produit du catalogue.

    Correspond à ton cahier des charges :
    - name, description
    - category : lien vers Category
    - price : prix de base
    - stock : stock disponible
    - images : ManyToMany avec ProductImage
    - attributes : JSON (tailles, couleurs, options...)
    - seo_data : JSON (meta_title, meta_description, keywords...)
    - is_active : visible ou non
    - flags : populaires, en promotion, etc. pour l'accueil
    """

    name = models.CharField(
        max_length=255,
        help_text="Nom du produit.",
    )
    slug = models.SlugField(
        max_length=255,
        unique=True,
        help_text="Slug SEO unique pour le produit.",
    )
    description = models.TextField(
        help_text="Description détaillée du produit.",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="products",
        help_text="Catégorie principale du produit.",
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Prix unitaire TTC du produit.",
    )
    stock = models.PositiveIntegerField(
        default=0,
        help_text="Quantité disponible en stock.",
    )
    images = models.ManyToManyField(
        ProductImage,
        related_name="products",
        blank=True,
        help_text="Images associées au produit.",
    )
    attributes = models.JSONField(
        default=dict,
        blank=True,
        help_text="Attributs du produit (ex: {\"taille\": \"M\", \"couleur\": \"Rouge\"}).",
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Indique si le produit est actif et visible sur le site.",
    )
    is_featured = models.BooleanField(
        default=False,
        help_text="Produit mis en avant (page d'accueil, sections spéciales).",
    )
    is_on_sale = models.BooleanField(
        default=False,
        help_text="Indique si le produit est en promotion.",
    )
    sale_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        blank=True,
        null=True,
        help_text="Prix promotionnel (si en promotion).",
    )
    seo_data = models.JSONField(
        default=dict,
        blank=True,
        help_text="Données SEO (meta_title, meta_description, etc.).",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Date et heure de création du produit.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Date et heure de dernière modification du produit.",
    )

    class Meta:
        verbose_name = "Produit"
        verbose_name_plural = "Produits"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

    @property
    def current_price(self):
        """
        Retourne le prix à afficher (prix promo si défini, sinon prix normal).
        """
        if self.is_on_sale and self.sale_price is not None:
            return self.sale_price
        return self.price

    def save(self, *args, **kwargs):
        if not self.slug:
            base_slug = slugify(self.name)
            slug = base_slug
            counter = 1
            while Product.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = slug
        super().save(*args, **kwargs)
