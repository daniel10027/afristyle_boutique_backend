from __future__ import annotations

from notifications.models import NotificationLog, NotificationChannel


class PushService:
    @staticmethod
    def send_push(device_token: str, title: str, body: str):
        # Mock – à intégrer avec Firebase ou OneSignal
        print(f"[PUSH] {device_token}: {title} - {body}")

        NotificationLog.objects.create(
            channel=NotificationChannel.PUSH,
            recipient=device_token,
            payload={"title": title, "body": body},
            status="sent",
        )
        return True
