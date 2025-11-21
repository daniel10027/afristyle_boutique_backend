from __future__ import annotations

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from blog.models import BlogCategory, Post, PostStatus

User = get_user_model()


class BlogAPITests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="author",
            email="author@example.com",
            password="StrongPass123!",
        )
        self.category = BlogCategory.objects.create(
            name="Tendances",
        )
        now = timezone.now()
        self.post_published = Post.objects.create(
            title="Article publié",
            category=self.category,
            author=self.user,
            content="Contenu publié",
            status=PostStatus.PUBLISHED,
            published_at=now - timezone.timedelta(days=1),
        )
        self.post_draft = Post.objects.create(
            title="Article brouillon",
            category=self.category,
            author=self.user,
            content="Contenu brouillon",
            status=PostStatus.DRAFT,
        )

    def test_list_published_posts(self):
        url = reverse("blog-posts-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        # Uniquement l’article publié
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(response.data["results"][0]["title"], "Article publié")

    def test_get_post_detail_by_slug(self):
        url = reverse("blog-posts-detail", kwargs={"slug": self.post_published.slug})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Article publié")

    def test_categories_list(self):
        url = reverse("blog-categories-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data["results"]), 1)
