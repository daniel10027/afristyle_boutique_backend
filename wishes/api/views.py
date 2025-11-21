from rest_framework import  permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ViewSet
from wishes.models import WishlistItem, Wishlist
from .serializers import WishlistSerializer
from catalog.models import Product


class WishlistViewSet(ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Wishlist.objects.filter(user=self.request.user)

    def list(self, request):
        wishlist, created = Wishlist.objects.get_or_create(user=request.user)
        serializer = WishlistSerializer(wishlist)
        return Response(serializer.data)

    @action(detail=False, methods=['post'])
    def add_item(self, request):
        product_id = request.data.get('product_id')
        try:
            product = Product.objects.get(id=product_id, is_active=True)
        except Product.DoesNotExist:
            return Response(
                {'detail': 'Produit non trouvé'},
                status=status.HTTP_404_NOT_FOUND
            )

        wishlist, created = Wishlist.objects.get_or_create(user=request.user)
        item, created = WishlistItem.objects.get_or_create(
            wishlist=wishlist,
            product=product
        )

        if created:
            return Response(
                {'detail': 'Produit ajouté à la liste de souhaits'},
                status=status.HTTP_201_CREATED
            )
        else:
            return Response(
                {'detail': 'Produit déjà dans la liste de souhaits'},
                status=status.HTTP_200_OK
            )

    @action(detail=False, methods=['delete'], url_path='remove-item/(?P<product_id>[^/.]+)')
    def remove_item(self, request, product_id=None):
        try:
            wishlist = Wishlist.objects.get(user=request.user)
            item = WishlistItem.objects.get(wishlist=wishlist, product_id=product_id)
            item.delete()
            return Response({'detail': 'Produit retiré de la liste de souhaits'})
        except WishlistItem.DoesNotExist:
            return Response(
                {'detail': 'Produit non trouvé dans la liste de souhaits'},
                status=status.HTTP_404_NOT_FOUND
            )