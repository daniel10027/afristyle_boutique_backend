from __future__ import annotations

from django.contrib import admin

from payments.models import Payment, PaymentStatus, PaymentProvider


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        "reference",
        "order",
        "provider",
        "amount",
        "currency",
        "status",
        "created_at",
    )
    list_filter = ("provider", "status", "currency", "created_at")
    search_fields = ("reference", "external_reference", "order__id")
    readonly_fields = ("created_at", "updated_at", "raw_response")
    ordering = ("-created_at",)