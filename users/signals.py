from __future__ import annotations

from django.contrib.auth import get_user_model
from django.db.models.signals import post_save
from django.dispatch import receiver

from users.tasks import send_welcome_email

User = get_user_model()


@receiver(post_save, sender=User)
def user_post_save(sender, instance: User, created: bool, **kwargs):
    """
    Signal déclenché à la création d'un utilisateur.

    - Envoie un email de bienvenue en asynchrone.
    - Plus tard on pourra générer un token de vérification d'email, etc.
    """
    if created:
        send_welcome_email.delay(instance.id)
