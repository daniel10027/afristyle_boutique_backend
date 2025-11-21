from __future__ import annotations

from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Modèle utilisateur principal de la plateforme AfriStyle Boutique.

    Hérite de AbstractUser et ajoute :
    - phone : numéro de téléphone de l'utilisateur
    - avatar : photo de profil
    - email_verified : indique si l'email a été vérifié
    - preferences : JSON libre pour stocker les préférences (theme, langue, etc.)
    - location : position géographique (GeoDjango PointField)
    - created_at : date de création du compte
    """

    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        help_text="Numéro de téléphone principal de l'utilisateur.",
    )
    avatar = models.ImageField(
        upload_to="users/avatars/",
        blank=True,
        null=True,
        help_text="Photo de profil de l'utilisateur.",
    )
    email_verified = models.BooleanField(
        default=False,
        help_text="Indique si l'adresse email a été vérifiée.",
    )
    preferences = models.JSONField(
        default=dict,
        blank=True,
        help_text="Préférences utilisateur (theme, notifications, etc.) au format JSON.",
    )
    # Remplacez le PointField par un CharField temporairement
    location = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Localisation géographique (à migrer vers PointField plus tard).",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Date et heure de création du compte utilisateur.",
    )

    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"
        ordering = ["-created_at"]
        db_table = 'users_user'

    def __str__(self) -> str:
        if self.get_full_name():
            return f"{self.get_full_name()} ({self.username})"
        return self.username


class UserAddress(models.Model):
    """
    Adresse postale rattachée à un utilisateur.

    Permet à un utilisateur d'avoir plusieurs adresses :
    - facturation
    - livraison
    - etc.
    """

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="addresses",
        help_text="Utilisateur propriétaire de cette adresse.",
    )
    label = models.CharField(
        max_length=100,
        help_text="Libellé de l'adresse (ex: Maison, Bureau, Autre...).",
    )
    full_name = models.CharField(
        max_length=255,
        help_text="Nom complet du destinataire pour cette adresse.",
    )
    phone = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        help_text="Numéro de téléphone associé à cette adresse.",
    )
    address_line1 = models.CharField(
        max_length=255,
        help_text="Ligne d'adresse principale.",
    )
    address_line2 = models.CharField(
        max_length=255,
        blank=True,
        null=True,
        help_text="Complément d'adresse (facultatif).",
    )
    city = models.CharField(
        max_length=100,
        help_text="Ville de l'adresse.",
    )
    state = models.CharField(
        max_length=100,
        blank=True,
        null=True,
        help_text="Région/Etat (facultatif).",
    )
    country = models.CharField(
        max_length=100,
        default="Côte d'Ivoire",
        help_text="Pays de l'adresse.",
    )
    postal_code = models.CharField(
        max_length=20,
        blank=True,
        null=True,
        help_text="Code postal (facultatif).",
    )
    is_default = models.BooleanField(
        default=False,
        help_text="Indique s'il s'agit de l'adresse par défaut.",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        help_text="Date et heure de création de l'adresse.",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        help_text="Date et heure de dernière modification de l'adresse.",
    )

    class Meta:
        verbose_name = "Adresse utilisateur"
        verbose_name_plural = "Adresses utilisateur"
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"{self.label} - {self.user}"