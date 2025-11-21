from __future__ import annotations

from django.contrib import admin

from cms.models import Page, PageStatus


@admin.register(Page)
class PageAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "slug",
        "status",
        "is_homepage",
        "template_key",
        "published_at",
        "created_at",
    )
    list_filter = ("status", "is_homepage", "template_key", "created_at", "published_at")
    search_fields = ("title", "slug", "content", "seo_title", "seo_description")
    prepopulated_fields = {"slug": ("title",)}
    ordering = ("title",)
    readonly_fields = ("created_at", "updated_at")
    list_editable = ("status", "is_homepage", "template_key")
