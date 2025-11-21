from __future__ import annotations

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers

from users.models import UserAddress

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """
    Sérialiseur de base pour exposer un utilisateur.
    """

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "phone",
            "avatar",
            "email_verified",
            "preferences",
            "location",
            "created_at",
        ]
        read_only_fields = ("id", "email_verified", "created_at")


class UserMeSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour récupérer/mettre à jour le profil connecté.
    """

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "first_name",
            "last_name",
            "email",
            "phone",
            "avatar",
            "preferences",
            "location",
        ]
        read_only_fields = ("id", "email")


class UserRegisterSerializer(serializers.ModelSerializer):
    """
    Sérialiseur d'inscription utilisateur.
    """

    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "phone",
            "password",
            "first_name",
            "last_name",
        ]

    def validate_password(self, value: str) -> str:
        validate_password(value)
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")
        user = User(**validated_data)
        user.set_password(password)
        user.email_verified = False
        user.save()
        return user


class UserLoginSerializer(serializers.Serializer):
    """
    Sérialiseur de login (username ou email + password).
    """

    username_or_email = serializers.CharField()
    password = serializers.CharField(write_only=True)


class UserAddressSerializer(serializers.ModelSerializer):
    """
    Sérialiseur pour les adresses utilisateur.
    """

    class Meta:
        model = UserAddress
        fields = [
            "id",
            "label",
            "full_name",
            "phone",
            "address_line1",
            "address_line2",
            "city",
            "state",
            "country",
            "postal_code",
            "is_default",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ("id", "created_at", "updated_at")

    def create(self, validated_data):
        user = self.context["request"].user
        is_default = validated_data.get("is_default", False)

        if is_default:
            UserAddress.objects.filter(user=user, is_default=True).update(is_default=False)

        return UserAddress.objects.create(user=user, **validated_data)

