"""
Settings de base pour AfriStyle Boutique.

Ces paramètres sont communs à tous les environnements (local, staging, production, tests).
Les surcharges spécifiques se font dans :
- local.py
- staging.py
- production.py
- tests.py
"""

from __future__ import annotations

import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured

BASE_DIR = Path(__file__).resolve().parent.parent.parent


def get_env(name: str, default: str | None = None, required: bool = False) -> str:
    """
    Récupère une variable d'environnement de manière sécurisée.

    :param name: Nom de la variable d'environnement
    :param default: Valeur par défaut si non trouvée
    :param required: Si True et que la variable est absente, lève une erreur
    """
    value = os.getenv(name, default)
    if required and value is None:
        raise ImproperlyConfigured(f"La variable d'environnement {name} est requise.")
    return value  # type: ignore[return-value]


# ==========================
#  PARAMETRES GENERAUX
# ==========================

SECRET_KEY = get_env("DJANGO_SECRET_KEY", "dev-insecure-secret-key")  # à override en prod
DEBUG = False

ALLOWED_HOSTS: list[str] = get_env("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1").split(",")

SITE_NAME = "AfriStyle Boutique"

# ==========================
#  APPLICATIONS INSTALLEES
# ==========================

DJANGO_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.gis",
]


THIRD_PARTY_APPS = [
    "rest_framework",
    "rest_framework.authtoken",
    "drf_spectacular",
    "corsheaders",
]

LOCAL_APPS = [
    "core",
    "users",
    "catalog",
    "orders",
    "payments",
    "shipping",
    "marketing",
    "blog",
    "analytics",
    "cms",
    "notifications",
    "search",
    'wishes',
    'chat'
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

# ==========================
#  MIDDLEWARE
# ==========================

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "afristyle_backend.urls"

# ==========================
#  TEMPLATES
# ==========================

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.debug",
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "afristyle_backend.wsgi.application"
ASGI_APPLICATION = "afristyle_backend.asgi.application"

# ==========================
# BASE DE DONNEES
# ==========================

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": get_env("POSTGRES_DB", "afristyle_db"),
        "USER": get_env("POSTGRES_USER", "postgres"),
        "PASSWORD": get_env("POSTGRES_PASSWORD", "postgres"),
        "HOST": get_env("POSTGRES_HOST", "localhost"),
        "PORT": get_env("POSTGRES_PORT", "5432"),
    }
}

# ==========================
#  AUTH / UTILISATEURS
# ==========================

AUTH_USER_MODEL = "users.User"

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.MinimumLengthValidator",
        "OPTIONS": {"min_length": 8},
    },
    {
        "NAME": "django.contrib.auth.password_validation.CommonPasswordValidator",
    },
    {
        "NAME": "django.contrib.auth.password_validation.NumericPasswordValidator",
    },
]

# ==========================
#  INTERNATIONALISATION
# ==========================

LANGUAGE_CODE = "fr-fr"
TIME_ZONE = "Africa/Abidjan"
USE_I18N = True
USE_TZ = True

# ==========================
#  STATICS & MEDIAS
# ==========================

STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
STATICFILES_DIRS = [BASE_DIR / "static"]

MEDIA_URL = "/media/"
MEDIA_ROOT = BASE_DIR / "media"

# ==========================
#  REST FRAMEWORK
# ==========================

REST_FRAMEWORK = {
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework.authentication.SessionAuthentication",
        "rest_framework.authentication.TokenAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticatedOrReadOnly",
    ],
    "DEFAULT_PAGINATION_CLASS": "core.pagination.StandardResultsSetPagination",
    "PAGE_SIZE": 20,
}

SPECTACULAR_SETTINGS = {
    "TITLE": "AfriStyle Boutique API",
    "DESCRIPTION": "API e-commerce AfriStyle Boutique (Côte d'Ivoire).",
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}

# ==========================
#  CORS
# ==========================

CORS_ALLOW_CREDENTIALS = True
CORS_ALLOWED_ORIGINS = get_env(
    "CORS_ALLOWED_ORIGINS",
    "http://localhost:3000,http://127.0.0.1:3000,http://localhost:8000",
).split(",")

# ==========================
#  LOGGING
# ==========================

LOG_LEVEL = get_env("DJANGO_LOG_LEVEL", "INFO")

LOG_DIR = BASE_DIR / "logs"
LOG_DIR.mkdir(exist_ok=True)

LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {
        "verbose": {
            "format": "[{asctime}] {levelname} {name} ({lineno}) - {message}",
            "style": "{",
        },
        "simple": {
            "format": "{levelname} {message}",
            "style": "{",
        },
    },
    "handlers": {
        "console": {
            "class": "logging.StreamHandler",
            "formatter": "verbose",
        },
        "file": {
            "class": "logging.FileHandler",
            "filename": BASE_DIR / "logs" / "afristyle.log",
            "formatter": "verbose",
        },
    },
    "loggers": {
        "django": {
            "handlers": ["console", "file"],
            "level": LOG_LEVEL,
            "propagate": True,
        },
        "afristyle": {
            "handlers": ["console", "file"],
            "level": LOG_LEVEL,
            "propagate": False,
        },
    },
}

# ==========================
#  CACHE (REDIS)
# ==========================

REDIS_URL = get_env("REDIS_URL", "redis://localhost:6379/0")

CACHES = {
    "default": {
        "BACKEND": "django.core.cache.backends.redis.RedisCache",
        "LOCATION": REDIS_URL,
    }
}

SESSION_ENGINE = "django.contrib.sessions.backends.cache"
SESSION_CACHE_ALIAS = "default"

# ==========================
#  CELERY
# ==========================

CELERY_BROKER_URL = get_env("CELERY_BROKER_URL", REDIS_URL)
CELERY_RESULT_BACKEND = get_env("CELERY_RESULT_BACKEND", REDIS_URL)
CELERY_ACCEPT_CONTENT = ["json"]
CELERY_TASK_SERIALIZER = "json"
CELERY_RESULT_SERIALIZER = "json"
CELERY_TIMEZONE = TIME_ZONE

# ==========================
#  ELASTICSEARCH
# ==========================

ELASTICSEARCH_DSL = {
    'default': {
        'hosts': get_env('ELASTICSEARCH_HOSTS', 'localhost:9200'),
        'timeout': 30,
    }
}

ELASTICSEARCH_DSL_INDEX_SETTINGS = {
    'number_of_shards': 1,
    'number_of_replicas': 0,
}

ELASTICSEARCH_DSL_AUTOSYNC = get_env('ELASTICSEARCH_AUTOSYNC', 'false').lower() == 'true'
ELASTICSEARCH_DSL_SIGNAL_PROCESSOR = 'django_elasticsearch_dsl.signals.RealTimeSignalProcessor'

# ==========================
#  EMAIL
# ==========================

EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
EMAIL_HOST = get_env("EMAIL_HOST", "localhost")
EMAIL_PORT = int(get_env("EMAIL_PORT", "25"))
EMAIL_HOST_USER = get_env("EMAIL_HOST_USER", "")
EMAIL_HOST_PASSWORD = get_env("EMAIL_HOST_PASSWORD", "")
EMAIL_USE_TLS = get_env("EMAIL_USE_TLS", "false").lower() == "true"
DEFAULT_FROM_EMAIL = get_env("DEFAULT_FROM_EMAIL", "no-reply@afristyle.ci")


# Configuration Celery avancée
CELERY_BEAT_SCHEDULE = {
    'cleanup-expired-carts': {
        'task': 'orders.tasks.auto_cancel_unpaid_orders',
        'schedule': 3600.0,  # Toutes les heures
    },
    'send-abandoned-cart-reminders': {
        'task': 'marketing.tasks.send_abandoned_cart_reminders',
        'schedule': 1800.0,  # Toutes les 30 minutes
    },
    'reconcile-pending-payments': {
        'task': 'payments.tasks.reconcile_pending_payments',
        'schedule': 7200.0,  # Toutes les 2 heures
    },
}

GOOGLE_MAPS_API_KEY = get_env("GOOGLE_MAPS_API_KEY", "")
GEOCODING_SERVICE = "google"  # ou "openstreetmap"

# Configuration PostGIS
if 'postgis' in DATABASES['default']['ENGINE']:
    GDAL_LIBRARY_PATH = '/usr/lib/libgdal.so'
    GEOS_LIBRARY_PATH = '/usr/lib/libgeos_c.so'