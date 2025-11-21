from __future__ import annotations

from rest_framework import serializers

from blog.models import BlogCategory, Post


class BlogCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = BlogCategory
        fields = ["id", "name", "slug", "description", "is_active"]

class PostListSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour la liste des articles (résumé).
    """

    category = BlogCategorySerializer(read_only=True)
    author_name = serializers.SerializerMethodField()
    cover_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = [
            "id",
            "title",
            "slug",
            "excerpt",
            "cover_image_url",
            "category",
            "author_name",
            "published_at",
        ]

    def get_author_name(self, obj: Post) -> str | None:
        if obj.author:
            full = obj.author.get_full_name()
            return full or obj.author.username
        return None

    def get_cover_image_url(self, obj: Post) -> str | None:
        if obj.cover_image:
            try:
                return obj.cover_image.url
            except ValueError:
                return None
        return None


class PostDetailSerializer(serializers.ModelSerializer):
    """
    Détail complet d’un article.
    """

    category = BlogCategorySerializer(read_only=True)
    author_name = serializers.SerializerMethodField()
    cover_image_url = serializers.SerializerMethodField()

    class Meta:
        model = Post
        fields = [
            "id",
            "title",
            "slug",
            "excerpt",
            "content",
            "cover_image_url",
            "category",
            "author_name",
            "status",
            "published_at",
            "seo_title",
            "seo_description",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields

    def get_author_name(self, obj: Post) -> str | None:
        if obj.author:
            full = obj.author.get_full_name()
            return full or obj.author.username
        return None

    def get_cover_image_url(self, obj: Post) -> str | None:
        if obj.cover_image:
            try:
                return obj.cover_image.url
            except ValueError:
                return None
        return None
