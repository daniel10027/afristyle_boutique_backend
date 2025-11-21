from rest_framework import generics, permissions, status
from rest_framework.response import Response

from notifications.api.serializers import TestNotificationSerializer
from notifications.tasks import send_email_async, send_sms_async, send_push_async


class NotificationTestView(generics.GenericAPIView):
    permission_classes = [permissions.IsAdminUser]
    serializer_class = TestNotificationSerializer

    def post(self, request):
        data = self.get_serializer(data=request.data)
        data.is_valid(raise_exception=True)

        channel = data.validated_data["channel"]

        if channel == "email":
            send_email_async.delay(
                recipient=data.validated_data["recipient"],
                subject=data.validated_data.get("subject", "Test Email"),
                template=data.validated_data.get("template", "notifications/base_email.html"),
                context=data.validated_data.get("context", {}),
            )
        elif channel == "sms":
            send_sms_async.delay(
                recipient_phone=data.validated_data["recipient"],
                message=data.validated_data.get("message", "Test SMS"),
            )
        else:
            send_push_async.delay(
                device_token=data.validated_data["recipient"],
                title=data.validated_data.get("subject", "Test"),
                body=data.validated_data.get("message", "Hello Push"),
            )

        return Response({"status": "queued"}, status=status.HTTP_202_ACCEPTED)
