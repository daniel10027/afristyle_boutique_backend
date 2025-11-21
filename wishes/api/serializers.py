from rest_framework import serializers
from catalog.api.serializers import ProductListSerializer
from wishes.models import WishlistItem, Wishlist


class WishlistItemSerializer(serializers.ModelSerializer):
    product = ProductListSerializer(read_only=True)

    class Meta:
        model = WishlistItem
        fields = ['id', 'product', 'added_at']


class WishlistSerializer(serializers.ModelSerializer):
    items = WishlistItemSerializer(many=True, read_only=True)
    items_count = serializers.IntegerField(source='items.count', read_only=True)

    class Meta:
        model = Wishlist
        fields = ['id', 'items', 'items_count', 'created_at', 'updated_at']

