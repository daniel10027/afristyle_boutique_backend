from __future__ import annotations

import os

from celery import Celery

# On pointe vers le settings Django
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "afristyle_backend.settings")

app = Celery("afristyle_backend")

# Charge la config depuis les settings Django (préfixe CELERY_)
app.config_from_object("django.conf:settings", namespace="CELERY")

# Auto-discovery des tâches dans toutes les apps installées
app.autodiscover_tasks()


@app.task(bind=True)
def debug_task(self):
    print(f"Request: {self.request!r}")
