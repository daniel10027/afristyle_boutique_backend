"""
Settings pour l'environnement local (développement).
"""

from .base import *  # noqa

DEBUG = True

# En dev, on accepte tout (tu peux restreindre si tu veux)
ALLOWED_HOSTS = ["*"]

# CORS permissif en dev
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

# Emails logués en console
EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
