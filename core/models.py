from __future__ import annotations

import uuid

from django.db import models
from django.utils import timezone


class TimeStampedModel(models.Model):
    """
    Modèle abstrait ajoutant :
    - created_at : date de création
    - updated_at : date de dernière modification
    """

    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Date de création de l'enregistrement.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Date de dernière modification de l'enregistrement.",
    )

    class Meta:
        abstract = True


class UUIDModel(models.Model):
    """
    Modèle abstrait avec clé primaire UUID.
    """

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False,
        help_text="Identifiant unique (UUID).",
    )

    class Meta:
        abstract = True


class SoftDeletableModel(models.Model):
    """
    Modèle abstrait pour soft delete.

    - is_deleted : flag logique
    - deleted_at : date de suppression
    """

    is_deleted = models.BooleanField(
        default=False,
        help_text="Indique si l'enregistrement est marqué comme supprimé.",
    )
    deleted_at = models.DateTimeField(
        blank=True,
        null=True,
        help_text="Date de suppression logique (soft delete).",
    )

    class Meta:
        abstract = True

    def delete(self, using=None, keep_parents=False):  # type: ignore[override]
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.save(update_fields=["is_deleted", "deleted_at"])

    def hard_delete(self, using=None, keep_parents=False):
        """
        Suppression physique définitive.
        """
        super().delete(using=using, keep_parents=keep_parents)


class SiteSettings(models.Model):
    site_name = models.CharField(max_length=255, default="AfriStyle Boutique")
    logo = models.ImageField(upload_to='site/logo/', null=True, blank=True)
    favicon = models.ImageField(upload_to='site/favicon/', null=True, blank=True)

    # Thème
    primary_color = models.CharField(max_length=7, default="#3B82F6")  # Bleu
    secondary_color = models.CharField(max_length=7, default="#10B981")  # Vert
    accent_color = models.CharField(max_length=7, default="#F59E0B")  # Orange

    # Mode sombre
    dark_primary_color = models.CharField(max_length=7, default="#1E40AF")
    dark_secondary_color = models.CharField(max_length=7, default="#047857")
    dark_accent_color = models.CharField(max_length=7, default="#D97706")

    # Paramètres
    enable_dark_mode = models.BooleanField(default=True)
    default_theme = models.CharField(
        max_length=10,
        choices=[('light', 'Clair'), ('dark', 'Sombre'), ('auto', 'Auto')],
        default='auto'
    )

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Configuration du site"
        verbose_name_plural = "Configurations du site"

    def save(self, *args, **kwargs):
        # S'assurer qu'il n'y a qu'une seule instance
        self.__class__.objects.exclude(id=self.id).delete()
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, created = cls.objects.get_or_create(pk=1)
        return obj