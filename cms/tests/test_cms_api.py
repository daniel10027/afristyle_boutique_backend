from __future__ import annotations

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from cms.models import Page, PageStatus


class CmsAPITests(APITestCase):
    def setUp(self):
        now = timezone.now()
        self.page_published = Page.objects.create(
            title="À propos",
            content="Contenu de la page À propos",
            status=PageStatus.PUBLISHED,
            published_at=now - timezone.timedelta(days=1),
        )
        self.homepage = Page.objects.create(
            title="Accueil",
            content="Bienvenue sur AfriStyle Boutique",
            status=PageStatus.PUBLISHED,
            published_at=now - timezone.timedelta(days=1),
            is_homepage=True,
            template_key="homepage",
        )

    def test_list_pages(self):
        url = reverse("cms-pages-list")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data["results"]), 2)

    def test_page_detail_by_slug(self):
        url = reverse("cms-pages-detail", kwargs={"slug": self.page_published.slug})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "À propos")

    def test_homepage_endpoint(self):
        url = reverse("cms-homepage")
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Accueil")
