from __future__ import annotations

from django.urls import path, include
from rest_framework.routers import DefaultRouter

from users.api.views import RegisterView, LoginView, MeView, UserAddressViewSet

router = DefaultRouter()
router.register("addresses", UserAddressViewSet, basename="user-addresses")

urlpatterns = [
    path("register/", RegisterView.as_view(), name="user-register"),
    path("login/", LoginView.as_view(), name="user-login"),
    path("me/", MeView.as_view(), name="user-me"),
    path("", include(router.urls)),
]
