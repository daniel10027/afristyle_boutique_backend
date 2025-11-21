"""
Settings pour l'environnement de staging (pré-production).
"""

from .base import *  # noqa

DEBUG = False

ALLOWED_HOSTS = [h for h in ALLOWED_HOSTS if h]

SECURE_SSL_REDIRECT = False  # activable si staging en HTTPS
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
