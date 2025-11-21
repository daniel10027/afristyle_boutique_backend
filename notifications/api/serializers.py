from rest_framework import serializers


class TestNotificationSerializer(serializers.Serializer):
    channel = serializers.ChoiceField(choices=["email", "sms", "push"])
    recipient = serializers.CharField()
    subject = serializers.CharField(required=False)
    message = serializers.CharField(required=False)
    template = serializers.CharField(required=False)
    context = serializers.JSONField(required=False)
