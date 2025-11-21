from __future__ import annotations

from django.urls import path

from blog.api.views import (
    BlogCategoryListView,
    PostListView,
    PostDetailView,
)

urlpatterns = [
    path("categories/", BlogCategoryListView.as_view(), name="blog-categories-list"),
    path("posts/", PostListView.as_view(), name="blog-posts-list"),
    path("posts/<slug:slug>/", PostDetailView.as_view(), name="blog-posts-detail"),
]
