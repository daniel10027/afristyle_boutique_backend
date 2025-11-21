from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.conf import settings
from django.utils import timezone

from notifications.models import NotificationLog, NotificationChannel


class EmailNotificationService:
    @staticmethod
    def send_email(recipient, subject, template_name, context, template_obj=None):
        try:
            # Rendu des templates
            html_content = render_to_string(template_name, context)
            text_content = render_to_string(
                template_name.replace('.html', '.txt'),
                context
            )

            # Création de l'email
            email = EmailMultiAlternatives(
                subject=subject,
                body=text_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[recipient]
            )
            email.attach_alternative(html_content, "text/html")

            # Envoi
            result = email.send()

            # Log
            NotificationLog.objects.create(
                channel=NotificationChannel.EMAIL,
                recipient=recipient,
                template=template_obj,
                payload=context,
                status="sent" if result else "failed",
                sent_at=timezone.now() if result else None
            )

            return result > 0

        except Exception as e:
            # Log de l'erreur
            NotificationLog.objects.create(
                channel=NotificationChannel.EMAIL,
                recipient=recipient,
                template=template_obj,
                payload={"error": str(e), **context},
                status="failed"
            )
            return False