from __future__ import annotations

from typing import Tuple

from django.contrib.auth import authenticate, get_user_model
from django.db import transaction
from rest_framework.authtoken.models import Token

User = get_user_model()


class AuthenticationError(Exception):
    """Erreur métier pour les échecs d'authentification."""


@transaction.atomic
def login_with_username_or_email(username_or_email: str, password: str) -> Tuple[User, Token]:
    """
    Authentifie un utilisateur avec username ou email, et retourne
    le couple (user, token d'authentification DRF).
    """
    # On essaie d'abord par username
    user = authenticate(username=username_or_email, password=password)

    if user is None:
        # On tente par email
        try:
            candidate = User.objects.get(email__iexact=username_or_email)
        except User.DoesNotExist:
            raise AuthenticationError("Identifiants invalides.")

        user = authenticate(username=candidate.username, password=password)

    if user is None:
        raise AuthenticationError("Identifiants invalides.")

    if not user.is_active:
        raise AuthenticationError("Ce compte est désactivé.")

    token, _ = Token.objects.get_or_create(user=user)
    return user, token
