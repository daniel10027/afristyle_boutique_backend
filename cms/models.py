from __future__ import annotations

from django.db import models
from django.utils import timezone

from core.utils import unique_slugify


class PageStatus(models.TextChoices):
    DRAFT = "draft", "Brouillon"
    PUBLISHED = "published", "Publié"

class Page(models.Model):
    """
    Page de contenu gérée par le CMS AfriStyle.

    Exemple :
    - Accueil
    - À propos
    - FAQ
    - Conditions générales
    - Politique de confidentialité
    """

    title = models.CharField(
        max_length=255,
        help_text="Titre de la page.",
    )
    slug = models.SlugField(
        max_length=255,
        unique=True,
        help_text="Slug SEO de la page (utilisé dans l’URL).",
    )
    excerpt = models.TextField(
        blank=True,
        null=True,
        help_text="Résumé ou introduction de la page.",
    )
    content = models.TextField(
        help_text="Contenu principal de la page (HTML ou markdown).",
    )

    status = models.CharField(
        max_length=20,
        choices=PageStatus.choices,
        default=PageStatus.DRAFT,
        help_text="Statut de la page.",
    )
    is_homepage = models.BooleanField(
        default=False,
        help_text="Indique si cette page est la page d’accueil.",
    )
    template_key = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Clé de template front (ex: 'homepage', 'landing', 'legal').",
    )

    seo_title = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Titre SEO (balise <title>), facultatif.",
    )
    seo_description = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Description SEO (meta description).",
    )

    published_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Date de publication effective.",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Date de création de la page.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Date de dernière mise à jour de la page.",
    )

    class Meta:
        verbose_name = "Page CMS"
        verbose_name_plural = "Pages CMS"
        ordering = ["title"]

    def __str__(self) -> str:
        return self.title

    @property
    def is_published(self) -> bool:
        if self.status != PageStatus.PUBLISHED:
            return False
        if self.published_at and self.published_at > timezone.now():
            return False
        return True

    def save(self, *args, **kwargs):
        if not self.slug:
            unique_slugify(self, self.title, slug_field_name="slug")

        # Si on publie sans date de publication, on la définit maintenant
        if self.status == PageStatus.PUBLISHED and self.published_at is None:
            self.published_at = timezone.now()

        # Si cette page est définie comme homepage, on désactive les autres
        if self.is_homepage:
            Page.objects.exclude(pk=self.pk).filter(is_homepage=True).update(is_homepage=False)

        super().save(*args, **kwargs)
