from __future__ import annotations

from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from users.api.serializers import (
    UserSerializer,
    UserMeSerializer,
    UserRegisterSerializer,
    UserLoginSerializer,
    UserAddressSerializer,
)
from users.models import UserAddress
from users.services.auth import login_with_username_or_email, AuthenticationError

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """
    Endpoint d'inscription d'un nouvel utilisateur.

    POST /api/users/register/
    """

    permission_classes = [permissions.AllowAny]
    serializer_class = UserRegisterSerializer


class LoginView(generics.GenericAPIView):
    """
    Endpoint de connexion utilisateur.

    POST /api/users/login/
    """

    permission_classes = [permissions.AllowAny]
    serializer_class = UserLoginSerializer

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        username_or_email = serializer.validated_data["username_or_email"]
        password = serializer.validated_data["password"]

        try:
            user, token = login_with_username_or_email(username_or_email, password)
        except AuthenticationError as e:
            return Response(
                {"detail": str(e)},
                status=status.HTTP_400_BAD_REQUEST,
            )

        data = {
            "token": token.key,
            "user": UserSerializer(user).data,
        }
        return Response(data, status=status.HTTP_200_OK)


class MeView(generics.RetrieveUpdateAPIView):
    """
    Endpoint pour consulter et mettre à jour le profil de l'utilisateur connecté.

    GET /api/users/me/
    PUT/PATCH /api/users/me/
    """

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserMeSerializer

    def get_object(self):
        return self.request.user


class UserAddressViewSet(viewsets.ModelViewSet):
    """
    CRUD des adresses utilisateur pour l'utilisateur connecté.

    /api/users/addresses/
    """

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserAddressSerializer

    def get_queryset(self):
        return UserAddress.objects.filter(user=self.request.user).order_by("-created_at")

    @action(detail=False, methods=["get"], url_path="default")
    def default_address(self, request):
        """
        Récupère l'adresse par défaut de l'utilisateur.
        """
        address = self.get_queryset().filter(is_default=True).first()
        if not address:
            return Response(
                {"detail": "Aucune adresse par défaut définie."},
                status=status.HTTP_404_NOT_FOUND,
            )
        serializer = self.get_serializer(address)
        return Response(serializer.data)
