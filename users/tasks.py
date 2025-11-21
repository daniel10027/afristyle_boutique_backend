# users/tasks.py
from __future__ import annotations

from celery import shared_task
from django.contrib.auth import get_user_model

from notifications.services.email_service import EmailNotificationService

User = get_user_model()


@shared_task
def send_welcome_email(user_id: int) -> None:
    """
    Tâche asynchrone pour envoyer un email de bienvenue à un nouvel utilisateur.

    Utilise le service EmailNotificationService et le template
    'notifications/base_email.html'.
    """
    try:
        user = User.objects.get(id=user_id)
    except User.DoesNotExist:
        return

    if not user.email:
        # Rien à envoyer si l'utilisateur n'a pas d'email
        return

    context = {
        "title": "Bienvenue sur AfriStyle Boutique",
        "user": user,
        "content": (
            "Nous sommes ravis de vous compter parmi nos clients. "
            "Vous pouvez dès maintenant parcourir notre catalogue et créer vos premières commandes."
        ),
    }

    EmailNotificationService.send_email(
        recipient=user.email,
        subject="Bienvenue sur AfriStyle Boutique",
        template_name="notifications/base_email.html",
        context=context,
    )
