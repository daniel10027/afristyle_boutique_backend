from rest_framework import serializers
from chat.models import ChatRoom, Message


class MessageSerializer(serializers.ModelSerializer):
    sender_name = serializers.CharField(source='sender.get_full_name', read_only=True)
    is_own = serializers.SerializerMethodField()

    class Meta:
        model = Message
        fields = ['id', 'sender', 'sender_name', 'content', 'is_read', 'timestamp', 'is_own']
        read_only_fields = ['id', 'sender', 'timestamp', 'is_own']

    def get_is_own(self, obj):
        request = self.context.get('request')
        return request and request.user == obj.sender


class ChatRoomSerializer(serializers.ModelSerializer):
    messages = MessageSerializer(many=True, read_only=True)
    user_name = serializers.CharField(source='user.get_full_name', read_only=True)
    unread_count = serializers.SerializerMethodField()

    class Meta:
        model = ChatRoom
        fields = ['id', 'user', 'user_name', 'messages', 'unread_count', 'created_at']

    def get_unread_count(self, obj):
        request = self.context.get('request')
        if request and request.user.is_staff:
            return obj.messages.filter(is_read=False).exclude(sender=obj.user).count()
        return 0


