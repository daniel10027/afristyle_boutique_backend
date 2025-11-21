from __future__ import annotations

from django.contrib import admin

from shipping.models import DeliveryZone, ShippingMethod, Shipment, ShipmentStatus


@admin.register(DeliveryZone)
class DeliveryZoneAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "base_fee", "extra_fee_per_km", "is_active")
    list_filter = ("city", "is_active")
    search_fields = ("name", "city")
    ordering = ("name",)


@admin.register(ShippingMethod)
class ShippingMethodAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "zone",
        "base_fee",
        "fee_per_km",
        "estimated_delay_minutes",
        "is_active",
    )
    list_filter = ("is_active", "zone")
    search_fields = ("name",)
    ordering = ("name",)


@admin.register(Shipment)
class ShipmentAdmin(admin.ModelAdmin):
    list_display = (
        "tracking_code",
        "order",
        "shipping_method",
        "status",
        "shipping_fee",
        "created_at",
        "delivered_at",
    )
    list_filter = ("status", "shipping_method", "created_at")
    search_fields = ("tracking_code", "order__id")
    readonly_fields = ("created_at", "updated_at", "delivered_at")
    ordering = ("-created_at",)
