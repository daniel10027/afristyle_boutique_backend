from rest_framework import serializers


class KPIResponseSerializer(serializers.Serializer):
    total_revenue = serializers.CharField()
    total_orders = serializers.IntegerField()
    new_customers = serializers.IntegerField()
    conversion_rate = serializers.FloatField()
    top_products = serializers.ListField()
