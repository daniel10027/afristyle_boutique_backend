from __future__ import annotations

from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "core"
    verbose_name = "Core AfriStyle"

    def ready(self):
        """
        Hook d'initialisation de l'app core.
        On pourra y brancher des signaux globaux si besoin.
        """
        # Exemple : import core.signals  # noqa
        pass
