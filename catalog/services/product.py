from __future__ import annotations

from typing import Optional

from django.db.models import QuerySet, Q

from catalog.models import Product, Category


def get_active_products() -> QuerySet[Product]:
    """
    Retourne tous les produits actifs.
    """
    return Product.objects.filter(is_active=True)


def get_featured_products(limit: int = 12) -> QuerySet[Product]:
    """
    Retourne les produits mis en avant (page d'accueil).
    """
    return (
        get_active_products()
        .filter(is_featured=True)
        .order_by("-created_at")[:limit]
    )


def get_products_by_category_slug(slug: str) -> QuerySet[Product]:
    """
    Retourne les produits actifs pour une catégorie donnée (par slug).
    Inclut les sous-catégories de manière simple (côté UI on peut raffiner).
    """
    try:
        category = Category.objects.get(slug=slug, is_active=True)
    except Category.DoesNotExist:
        return Product.objects.none()

    # Tous les produits de cette catégorie (pour l'instant on ne gère pas la descendance récursive)
    return get_active_products().filter(category=category)


def search_products(
    query: Optional[str] = None,
    category_slug: Optional[str] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
) -> QuerySet[Product]:
    """
    Recherche simple sur les produits (en attendant l'intégration Elasticsearch).

    - query : recherche sur name/description
    - category_slug : filtre par catégorie
    - min_price / max_price : filtre par prix
    """
    qs = get_active_products()

    if query:
        qs = qs.filter(
            Q(name__icontains=query) | Q(description__icontains=query)
        )

    if category_slug:
        qs = qs.filter(category__slug=category_slug)

    if min_price is not None:
        qs = qs.filter(price__gte=min_price)

    if max_price is not None:
        qs = qs.filter(price__lte=max_price)

    return qs.order_by("-created_at")
