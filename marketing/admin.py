from __future__ import annotations

from django.contrib import admin

from marketing.models import Promotion, Coupon, AbandonedCart


@admin.register(Promotion)
class PromotionAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "scope",
        "is_active",
        "is_flash_sale",
        "start_at",
        "end_at",
        "priority",
    )
    list_filter = ("scope", "is_active", "is_flash_sale", "start_at", "end_at")
    search_fields = ("name", "description", "slug")
    prepopulated_fields = {"slug": ("name",)}
    filter_horizontal = ("products", "categories")


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    list_display = (
        "code",
        "promotion",
        "is_active",
        "start_at",
        "end_at",
        "usage_limit_total",
        "usage_count",
    )
    list_filter = ("is_active", "start_at", "end_at")
    search_fields = ("code", "description")


@admin.register(AbandonedCart)
class AbandonedCartAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "user",
        "email",
        "last_activity_at",
        "last_reminder_at",
        "reminder_count",
        "resolved",
    )
    list_filter = ("resolved",)
    search_fields = ("user__username", "email")
