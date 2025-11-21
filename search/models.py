from __future__ import annotations

from django.conf import settings
from django.db import models
from django.utils import timezone


class SearchQueryLog(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="search_queries",
    )
    query = models.CharField(max_length=255)
    results_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Requête de recherche"
        verbose_name_plural = "Requêtes de recherche"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.query} ({self.results_count} résultats)"


class SearchIndexStatus(models.Model):
    """
    Permet de suivre l’état de l’index Elasticsearch produit.
    """

    index_name = models.CharField(max_length=255, unique=True)
    last_indexed_at = models.DateTimeField(null=True, blank=True)
    document_count = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Statut index de recherche"
        verbose_name_plural = "Statuts index de recherche"

    def __str__(self) -> str:
        return self.index_name
