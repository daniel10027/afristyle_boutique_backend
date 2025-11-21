from django.urls import path
from notifications.api.views import NotificationTestView

urlpatterns = [
    path("test/", NotificationTestView.as_view(), name="notifications-test"),
]