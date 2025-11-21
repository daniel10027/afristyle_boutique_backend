"""
Configuration spécifique pour Windows.
"""

from .base import *

# Sur Windows, on utilise PostgreSQL standard sans PostGIS pour le développement
DATABASES["default"]["ENGINE"] = "django.db.backends.postgresql"

# Désactiver complètement les apps GIS sur Windows
INSTALLED_APPS = [app for app in INSTALLED_APPS if app != 'django.contrib.gis']

# Désactiver les dépendances GDAL/GEOS
GEOS_LIBRARY_PATH = None
GDAL_LIBRARY_PATH = None

# Supprimer les middlewares GIS si présents
MIDDLEWARE = [mw for mw in MIDDLEWARE if 'gis' not in str(mw).lower()]