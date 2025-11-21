from __future__ import annotations

from rest_framework import viewsets, mixins, permissions, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.request import Request

from catalog.api.serializers import (
    CategorySerializer,
    ProductListSerializer,
    ProductDetailSerializer,
)
from catalog.models import Category, Product
from catalog.services.product import (
    get_featured_products,
    get_products_by_category_slug,
    search_products,
)


class CategoryViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    """
    API en lecture seule pour les catégories.

    /api/catalog/categories/
    /api/catalog/categories/{id}/
    """

    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"


class ProductViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, viewsets.GenericViewSet):
    """
    API en lecture seule pour les produits.

    /api/catalog/products/
    /api/catalog/products/{slug}/
    """

    queryset = Product.objects.select_related("category").prefetch_related("images").filter(
        is_active=True
    )
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"

    def get_serializer_class(self):
        if self.action == "retrieve":
            return ProductDetailSerializer
        return ProductListSerializer

    def list(self, request: Request, *args, **kwargs):
        """
        Liste des produits avec filtres basiques (query params) :

        - search : recherche texte
        - category : slug de catégorie
        - min_price / max_price : bornes de prix
        - featured=true : uniquement produits mis en avant
        """
        search_query = request.query_params.get("search")
        category_slug = request.query_params.get("category")
        min_price = request.query_params.get("min_price")
        max_price = request.query_params.get("max_price")
        featured = request.query_params.get("featured")

        try:
            min_price_value = float(min_price) if min_price is not None else None
        except ValueError:
            min_price_value = None

        try:
            max_price_value = float(max_price) if max_price is not None else None
        except ValueError:
            max_price_value = None

        if featured and featured.lower() == "true":
            queryset = get_featured_products()
        else:
            queryset = search_products(
                query=search_query,
                category_slug=category_slug,
                min_price=min_price_value,
                max_price=max_price_value,
            )

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = ProductListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = ProductListSerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"], url_path="by-category/(?P<category_slug>[^/.]+)")
    def by_category(self, request: Request, category_slug: str = None):
        """
        Liste les produits pour une catégorie donnée.

        /api/catalog/products/by-category/{category_slug}/
        """
        queryset = get_products_by_category_slug(category_slug)
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = ProductListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = ProductListSerializer(queryset, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"], url_path="featured")
    def featured(self, request: Request):
        """
        Liste les produits mis en avant.
        """
        queryset = get_featured_products()
        serializer = ProductListSerializer(queryset, many=True)
        return Response(serializer.data)


@api_view(["GET"])
@permission_classes([permissions.AllowAny])
def product_search_view(request: Request):
    """
    Endpoint dédié à la recherche de produits.

    GET /api/catalog/search/?q=...&category=...&min_price=&max_price=
    """
    query = request.query_params.get("q")
    category_slug = request.query_params.get("category")
    min_price = request.query_params.get("min_price")
    max_price = request.query_params.get("max_price")

    try:
        min_price_value = float(min_price) if min_price is not None else None
    except ValueError:
        min_price_value = None

    try:
        max_price_value = float(max_price) if max_price is not None else None
    except ValueError:
        max_price_value = None

    queryset = search_products(
        query=query,
        category_slug=category_slug,
        min_price=min_price_value,
        max_price=max_price_value,
    )

    page_number = request.query_params.get("page")
    page_size = request.query_params.get("page_size") or 20

    # Utilise la pagination DRF globale si besoin
    from rest_framework.pagination import PageNumberPagination

    paginator = PageNumberPagination()
    paginator.page_size = int(page_size)
    result_page = paginator.paginate_queryset(queryset, request)
    serializer = ProductListSerializer(result_page, many=True)
    return paginator.get_paginated_response(serializer.data)
