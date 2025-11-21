from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import api_view, permission_classes

from search.api.serializers import (
    ProductSearchResultSerializer,
    SearchRequestSerializer,
    AdvancedSearchSerializer
)
from search.services.search_service import AdvancedSearchService


class ProductSearchView(generics.GenericAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = SearchRequestSerializer

    def get(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)

        q = serializer.validated_data["q"]
        limit = serializer.validated_data["limit"]
        offset = serializer.validated_data["offset"]

        # Utilisation du service de recherche avancé
        results = AdvancedSearchService.search_products(
            query=q,
            page=(offset // limit) + 1,
            page_size=limit
        )

        return Response({
            "query": q,
            "count": results['total'],
            "results": ProductSearchResultSerializer(
                results['products'],
                many=True
            ).data,
            "pagination": {
                "page": results['page'],
                "page_size": results['page_size'],
                "has_next": results['has_next']
            }
        }, status=status.HTTP_200_OK)


class AdvancedSearchView(generics.GenericAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = AdvancedSearchSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        results = AdvancedSearchService.search_products(**serializer.validated_data)

        return Response(results, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def autocomplete_view(request):
    query = request.GET.get('q', '')
    limit = int(request.GET.get('limit', 10))

    suggestions = AdvancedSearchService.autocomplete_suggestions(query, limit)

    return Response({
        'query': query,
        'suggestions': suggestions
    })


@api_view(['GET'])
@permission_classes([permissions.AllowAny])
def similar_products_view(request, product_id):
    limit = int(request.GET.get('limit', 8))

    similar = AdvancedSearchService.similar_products(product_id, limit)

    return Response({
        'product_id': product_id,
        'similar_products': similar
    })