from django.contrib import admin

from notifications.models import NotificationTemplate, NotificationLog


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    list_display = ("name", "channel", "created_at")
    search_fields = ("name", "subject")


@admin.register(NotificationLog)
class NotificationLogAdmin(admin.ModelAdmin):
    list_display = ("channel", "recipient", "status", "created_at")
    search_fields = ("recipient", "channel", "status")
    list_filter = ("channel", "status", "created_at")
