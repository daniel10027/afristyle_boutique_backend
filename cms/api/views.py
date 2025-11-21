from __future__ import annotations

from django.utils import timezone
from rest_framework import generics, permissions

from cms.api.serializers import PageListSerializer, PageDetailSerializer
from cms.models import Page, PageStatus
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework import status


class PageListView(generics.ListAPIView):
    """
    Liste des pages publiées.

    GET /api/cms/pages/
    ?template_key=homepage
    """

    serializer_class = PageListSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        now = timezone.now()
        qs = Page.objects.filter(
            status=PageStatus.PUBLISHED,
            published_at__lte=now,
        ).order_by("title")

        template_key = self.request.query_params.get("template_key")
        if template_key:
            qs = qs.filter(template_key=template_key)

        return qs

class PageDetailView(generics.RetrieveAPIView):
    """
    Détail d’une page publiée (par slug).

    GET /api/cms/pages/{slug}/
    """

    serializer_class = PageDetailSerializer
    permission_classes = [permissions.AllowAny]
    lookup_field = "slug"

    def get_queryset(self):
        now = timezone.now()
        return Page.objects.filter(
            status=PageStatus.PUBLISHED,
            published_at__lte=now,
        )

class HomepageView(generics.GenericAPIView):
    """
    Retourne la page définie comme page d’accueil (si publiée).

    GET /api/cms/homepage/
    """

    serializer_class = PageDetailSerializer
    permission_classes = [permissions.AllowAny]

    def get(self, request: Request, *args, **kwargs):
        now = timezone.now()
        page = (
            Page.objects.filter(
                status=PageStatus.PUBLISHED,
                published_at__lte=now,
                is_homepage=True,
            )
            .order_by("-published_at", "-created_at")
            .first()
        )

        if not page:
            return Response(
                {"detail": "Aucune page d’accueil publiée définie."},
                status=status.HTTP_404_NOT_FOUND,
            )

        serializer = self.get_serializer(page)
        return Response(serializer.data, status=status.HTTP_200_OK)
