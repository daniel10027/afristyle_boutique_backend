from rest_framework import serializers
from core.models import SiteSettings


class SiteSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = SiteSettings
        fields = '__all__'
        read_only_fields = ['id', 'updated_at']


class ThemePreferencesSerializer(serializers.Serializer):
    theme = serializers.ChoiceField(choices=['light', 'dark', 'auto'])
    primary_color = serializers.CharField(required=False)
    secondary_color = serializers.CharField(required=False)
    accent_color = serializers.CharField(required=False)

