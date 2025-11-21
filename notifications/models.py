from __future__ import annotations

from django.contrib.auth import get_user_model
from django.db import models
from django.utils import timezone


class NotificationChannel(models.TextChoices):
    EMAIL = "email", "Email"
    SMS = "sms", "SMS"
    PUSH = "push", "Push Notification"


class NotificationTemplate(models.Model):
    """
    Template de notification réutilisable.
    """

    name = models.CharField(max_length=255, unique=True)
    subject = models.CharField(max_length=255)
    channel = models.CharField(max_length=20, choices=NotificationChannel.choices)
    body_html = models.TextField(blank=True, null=True)
    body_text = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Modèle de notification"
        verbose_name_plural = "Modèles de notifications"

    def __str__(self):
        return f"{self.name} ({self.channel})"


class NotificationLog(models.Model):
    """
    Historique complet de chaque envoi.
    """

    channel = models.CharField(max_length=20, choices=NotificationChannel.choices)
    recipient = models.CharField(max_length=255)
    template = models.ForeignKey(
        NotificationTemplate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="logs",
    )
    payload = models.JSONField(default=dict)
    status = models.CharField(max_length=50, default="pending")
    response = models.TextField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        verbose_name = "Historique notification"
        verbose_name_plural = "Historiques notifications"
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.channel} → {self.recipient} ({self.status})"
