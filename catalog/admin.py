from __future__ import annotations

from django.contrib import admin

from .models import Category, Product, ProductImage


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "parent", "is_active", "created_at")
    list_filter = ("is_active", "parent")
    search_fields = ("name", "description")
    prepopulated_fields = {"slug": ("name",)}
    ordering = ("name",)


class ProductImageInline(admin.TabularInline):
    model = Product.images.through
    extra = 1


@admin.register(ProductImage)
class ProductImageAdmin(admin.ModelAdmin):
    list_display = ("id", "alt_text", "is_main", "display_order", "created_at")
    list_filter = ("is_main",)
    search_fields = ("alt_text",)
    ordering = ("display_order", "id")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "price",
        "stock",
        "is_active",
        "is_featured",
        "is_on_sale",
        "created_at",
    )
    list_filter = ("category", "is_active", "is_featured", "is_on_sale")
    search_fields = ("name", "description", "slug")
    readonly_fields = ("created_at", "updated_at")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [ProductImageInline]
    ordering = ("name",)
