from __future__ import annotations

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as DjangoUserAdmin

from .models import User, UserAddress


@admin.register(User)
class UserAdmin(DjangoUserAdmin):
    """
    Configuration de l'interface d'administration pour le modèle User.
    """

    fieldsets = (
        (None, {"fields": ("username", "password")}),
        (
            "Informations personnelles",
            {"fields": ("first_name", "last_name", "email", "phone", "avatar")},
        ),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        (
            "Dates importantes",
            {"fields": ("last_login", "date_joined", "created_at")},
        ),
        (
            "Informations avancées",
            {"fields": ("email_verified", "preferences", "location")},
        ),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "username",
                    "email",
                    "phone",
                    "password1",
                    "password2",
                ),
            },
        ),
    )

    list_display = (
        "username",
        "email",
        "phone",
        "email_verified",
        "is_staff",
        "is_active",
        "created_at",
    )
    list_filter = ("is_staff", "is_superuser", "is_active", "email_verified")
    search_fields = ("username", "email", "phone", "first_name", "last_name")
    ordering = ("-created_at",)


@admin.register(UserAddress)
class UserAddressAdmin(admin.ModelAdmin):
    """
    Configuration de l'interface d'administration pour les adresses utilisateur.
    """

    list_display = (
        "user",
        "label",
        "city",
        "country",
        "is_default",
        "created_at",
    )
    list_filter = ("country", "city", "is_default")
    search_fields = ("user__username", "user__email", "label", "city", "address_line1")
    ordering = ("-created_at",)
