from __future__ import annotations

from django.conf import settings
from django.db import models
from django.utils import timezone

from core.utils import unique_slugify


class PostStatus(models.TextChoices):
    DRAFT = "draft", "Brouillon"
    PUBLISHED = "published", "Publié"


class BlogCategory(models.Model):
    """
    Catégorie d’articles de blog.

    - name : nom de la catégorie
    - slug : identifiant SEO
    - description : description optionnelle
    - is_active : visible ou non
    """

    name = models.CharField(
        max_length=255,
        help_text="Nom de la catégorie (ex: Tendances, Conseils beauté...).",
    )
    slug = models.SlugField(
        max_length=255,
        unique=True,
        help_text="Slug SEO de la catégorie.",
    )
    description = models.TextField(
        blank=True,
        null=True,
        help_text="Description de la catégorie.",
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Indique si la catégorie est active.",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Date de création de la catégorie.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Date de dernière mise à jour de la catégorie.",
    )

    class Meta:
        verbose_name = "Catégorie de blog"
        verbose_name_plural = "Catégories de blog"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            unique_slugify(self, self.name, slug_field_name="slug")
        super().save(*args, **kwargs)

class Post(models.Model):
    """
    Article de blog AfriStyle.

    - title : titre de l’article
    - slug : identifiant SEO unique
    - category : catégorie principale
    - author : auteur (User)
    - excerpt : résumé court
    - content : contenu HTML / markdown
    - cover_image : image de couverture
    - status : brouillon / publié
    - published_at : date de publication
    - seo_title / seo_description : métadonnées SEO
    """

    category = models.ForeignKey(
        BlogCategory,
        on_delete=models.SET_NULL,
        related_name="posts",
        blank=True,
        null=True,
        help_text="Catégorie principale de l’article (facultatif).",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        related_name="blog_posts",
        blank=True,
        null=True,
        help_text="Auteur de l’article.",
    )
    title = models.CharField(
        max_length=255,
        help_text="Titre de l’article.",
    )
    slug = models.SlugField(
        max_length=255,
        unique=True,
        help_text="Slug SEO de l’article.",
    )
    excerpt = models.TextField(
        blank=True,
        null=True,
        help_text="Résumé court de l’article (affiché en liste).",
    )
    content = models.TextField(
        help_text="Contenu complet de l’article (HTML ou markdown).",
    )
    cover_image = models.ImageField(
        upload_to="blog/covers/",
        blank=True,
        null=True,
        help_text="Image de couverture de l’article.",
    )
    status = models.CharField(
        max_length=20,
        choices=PostStatus.choices,
        default=PostStatus.DRAFT,
        help_text="Statut de l’article.",
    )
    published_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Date de publication de l’article.",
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
        help_text="Description SEO (balise meta description).",
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Date de création de l’article.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Date de dernière mise à jour de l’article.",
    )

    class Meta:
        verbose_name = "Article de blog"
        verbose_name_plural = "Articles de blog"
        ordering = ["-published_at", "-created_at"]

    def __str__(self) -> str:
        return self.title

    @property
    def is_published(self) -> bool:
        if self.status != PostStatus.PUBLISHED:
            return False
        if self.published_at and self.published_at > timezone.now():
            return False
        return True

    def save(self, *args, **kwargs):
        # Slug auto si non fourni
        if not self.slug:
            unique_slugify(self, self.title, slug_field_name="slug")

        # Si on passe le statut en "published" sans date, on la met maintenant
        if self.status == PostStatus.PUBLISHED and self.published_at is None:
            self.published_at = timezone.now()

        super().save(*args, **kwargs)
