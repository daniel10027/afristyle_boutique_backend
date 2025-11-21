from __future__ import annotations

from rest_framework import serializers

from catalog.models import Category, Product, ProductImage


class CategorySerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour les catégories (liste & détail).
    """

    class Meta:
        model = Category
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "parent",
            "image",
            "is_active",
        ]


class ProductImageSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour les images produit.
    """

    class Meta:
        model = ProductImage
        fields = [
            "id",
            "image",
            "alt_text",
            "is_main",
            "display_order",
        ]


class ProductListSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour la liste des produits (allégé).
    """

    category = CategorySerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    current_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True,
    )

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "category",
            "current_price",
            "is_on_sale",
            "is_featured",
            "stock",
            "images",
        ]


class ProductDetailSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour le détail d'un produit.
    """

    category = CategorySerializer(read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)
    current_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True,
    )

    class Meta:
        model = Product
        fields = [
            "id",
            "name",
            "slug",
            "description",
            "category",
            "price",
            "sale_price",
            "current_price",
            "stock",
            "attributes",
            "is_active",
            "is_featured",
            "is_on_sale",
            "seo_data",
            "images",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ("id", "created_at", "updated_at")
