from django.urls import reverse
from rest_framework.test import APITestCase
from rest_framework import status
from django.contrib.auth import get_user_model


User = get_user_model()


class NotificationAPITests(APITestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="admin123",
        )
        self.client.force_authenticate(self.admin)

    def test_send_email(self):
        url = reverse("notifications-test")
        payload = {
            "channel": "email",
            "recipient": "test@example.com",
            "subject": "Hello",
            "template": "notifications/base_email.html",
            "context": {"title": "Test"},
        }
        response = self.client.post(url, payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_202_ACCEPTED)
