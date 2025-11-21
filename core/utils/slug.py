from __future__ import annotations

from typing import Type

from django.db import models
from django.utils.text import slugify


def unique_slugify(
    instance: models.Model,
    value: str,
    slug_field_name: str = "slug",
    queryset=None,
) -> str:
    """
    Génère un slug unique pour une instance donnée.

    - instance : objet Django
    - value : texte à slugifier
    - slug_field_name : champ slug de l'instance
    - queryset : queryset à utiliser pour vérifier l'unicité
    """
    slug = slugify(value)
    slug_field = instance._meta.get_field(slug_field_name)

    if queryset is None:
        queryset = instance.__class__._default_manager.all()

    # Exclure l'instance actuelle
    if instance.pk is not None:
        queryset = queryset.exclude(pk=instance.pk)

    original_slug = slug
    counter = 1

    # Boucle jusqu'à trouver un slug unique
    while queryset.filter(**{slug_field_name: slug}).exists():
        slug = f"{original_slug}-{counter}"
        counter += 1

    setattr(instance, slug_field.attname, slug)
    return slug
