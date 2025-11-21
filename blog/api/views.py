from __future__ import annotations

from django.utils import timezone
from rest_framework import generics, permissions

from blog.api.serializers import (
    BlogCategorySerializer,
    PostListSerializer,
    PostDetailSerializer,
)
from blog.models import BlogCategory, Post, PostStatus
from rest_framework.request import Request


class BlogCategoryListView(generics.ListAPIView):
    """
    Liste des catégories de blog actives.

    GET /api/blog/categories/
    """

    serializer_class = BlogCategorySerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        return BlogCategory.objects.filter(is_active=True).order_by("name")

class PostListView(generics.ListAPIView):
    """
    Liste des articles publiés.

    GET /api/blog/posts/
    ?category=slug-categorie
    ?q=recherche
    """

    serializer_class = PostListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        now = timezone.now()
        qs = (
            Post.objects.filter(
                status=PostStatus.PUBLISHED,
                published_at__lte=now,
            )
            .select_related("category", "author")
            .order_by("-published_at", "-created_at")
        )

        category_slug = self.request.query_params.get("category")
        if category_slug:
            qs = qs.filter(category__slug=category_slug)

        q = self.request.query_params.get("q")
        if q:
            qs = qs.filter(title__icontains=q)

        return qs

class PostDetailView(generics.RetrieveAPIView):
    """
    Détail d’un article publié (par slug).

    GET /api/blog/posts/{slug}/
    """

    serializer_class = PostDetailSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"

    def get_queryset(self):
        now = timezone.now()
        return (
            Post.objects.filter(
                status=PostStatus.PUBLISHED,
                published_at__lte=now,
            )
            .select_related("category", "author")
            .order_by("-published_at", "-created_at")
        )
