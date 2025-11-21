from django.contrib import admin
from .models import ChatRoom, Message


class MessageInline(admin.TabularInline):
    model = Message
    extra = 0
    readonly_fields = ['sender', 'content', 'timestamp']


@admin.register(ChatRoom)
class ChatRoomAdmin(admin.ModelAdmin):
    list_display = ['user', 'created_at', 'is_active', 'unread_count']
    list_filter = ['is_active', 'created_at']
    inlines = [MessageInline]

    def unread_count(self, obj):
        return obj.messages.filter(is_read=False).exclude(sender=obj.user).count()

    unread_count.short_description = "Messages non lus"


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ['room', 'sender', 'content_preview', 'is_read', 'timestamp']
    list_filter = ['is_read', 'timestamp']
    search_fields = ['content', 'room__user__username']

    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content

    content_preview.short_description = "Contenu"
