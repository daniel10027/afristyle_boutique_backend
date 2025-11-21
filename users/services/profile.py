from __future__ import annotations

from typing import Any, Dict

from django.contrib.auth import get_user_model
from django.db import transaction

User = get_user_model()


@transaction.atomic
def update_user_preferences(user: User, preferences: Dict[str, Any]) -> User:
    """
    Met à jour le champ preferences d'un utilisateur.
    """
    current = user.preferences or {}
    current.update(preferences)
    user.preferences = current
    user.save(update_fields=["preferences"])
    return user
