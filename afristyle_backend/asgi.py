"""
ASGI config for AfriStyle Boutique.

Ce fichier expose l'application ASGI pour les serveurs compatibles (Daphne, Uvicorn, etc.)
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "afristyle_backend.settings")

application = get_asgi_application()
