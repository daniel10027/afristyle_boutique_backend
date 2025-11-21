from __future__ import annotations

from rest_framework import serializers

from cms.models import Page


class PageListSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour la liste des pages (résumé).
    """

    class Meta:
        model = Page
        fields = [
            "id",
            "title",
            "slug",
            "excerpt",
            "template_key",
            "is_homepage",
            "published_at",
        ]

class PageDetailSerializer(serializers.ModelSerializer):
    """
    Détail complet d'une page.
    """

    class Meta:
        model = Page
        fields = [
            "id",
            "title",
            "slug",
            "excerpt",
            "content",
            "status",
            "is_homepage",
            "template_key",
            "seo_title",
            "seo_description",
            "published_at",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields
