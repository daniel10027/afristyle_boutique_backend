from __future__ import annotations

from notifications.models import NotificationLog, NotificationChannel


class SMSService:
    @staticmethod
    def send_sms(recipient_phone: str, message: str):
        # Mock – à remplacer par Orange, MTN, Wave
        print(f"[SMS] Envoi à {recipient_phone}: {message}")

        NotificationLog.objects.create(
            channel=NotificationChannel.SMS,
            recipient=recipient_phone,
            payload={"message": message},
            status="sent",
        )
        return True
