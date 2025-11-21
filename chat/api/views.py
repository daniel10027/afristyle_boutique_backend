from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q
from chat.models import ChatRoom, Message
from chat.api.serializers import ChatRoomSerializer, MessageSerializer


class ChatRoomViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ChatRoomSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return ChatRoom.objects.all().order_by('-created_at')
        else:
            return ChatRoom.objects.filter(user=user)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context

    @action(detail=True, methods=['post'])
    def send_message(self, request, pk=None):
        room = self.get_object()
        content = request.data.get('content', '').strip()

        if not content:
            return Response(
                {'detail': 'Le message ne peut pas être vide'},
                status=status.HTTP_400_BAD_REQUEST
            )

        message = Message.objects.create(
            room=room,
            sender=request.user,
            content=content
        )

        serializer = MessageSerializer(message, context={'request': request})
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        room = self.get_object()
        # Marquer comme lus les messages de l'autre utilisateur
        room.messages.filter(is_read=False).exclude(sender=request.user).update(is_read=True)
        return Response({'detail': 'Messages marqués comme lus'})


class MessageViewSet(viewsets.ModelViewSet):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = MessageSerializer

    def get_queryset(self):
        user = self.request.user
        if user.is_staff:
            return Message.objects.all()
        else:
            return Message.objects.filter(room__user=user)

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context['request'] = self.request
        return context