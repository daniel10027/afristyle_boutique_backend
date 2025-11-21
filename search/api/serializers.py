from rest_framework import serializers

class ProductSearchResultSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    name = serializers.CharField()
    slug = serializers.CharField()
    description = serializers.CharField()
    price = serializers.FloatField()
    current_price = serializers.FloatField()
    category_name = serializers.CharField(allow_null=True)
    category_slug = serializers.CharField(allow_null=True)
    image_urls = serializers.ListField(child=serializers.CharField())
    is_featured = serializers.BooleanField()
    is_on_sale = serializers.BooleanField()
    stock = serializers.IntegerField()
    created_at = serializers.DateTimeField()

class SearchRequestSerializer(serializers.Serializer):
    q = serializers.CharField(required=False, allow_blank=True)
    limit = serializers.IntegerField(required=False, min_value=1, max_value=100, default=20)
    offset = serializers.IntegerField(required=False, min_value=0, default=0)

class AdvancedSearchSerializer(serializers.Serializer):
    query = serializers.CharField(required=False, allow_blank=True)
    category_slug = serializers.CharField(required=False, allow_blank=True)
    min_price = serializers.FloatField(required=False, min_value=0)
    max_price = serializers.FloatField(required=False, min_value=0)
    in_stock = serializers.BooleanField(default=True)
    featured = serializers.BooleanField(required=False)
    on_sale = serializers.BooleanField(required=False)
    sort_by = serializers.ChoiceField(
        choices=['name', 'price', 'created_at'],
        default='created_at'
    )
    sort_order = serializers.ChoiceField(
        choices=['asc', 'desc'],
        default='desc'
    )
    page = serializers.IntegerField(default=1, min_value=1)
    page_size = serializers.IntegerField(default=20, min_value=1, max_value=100)