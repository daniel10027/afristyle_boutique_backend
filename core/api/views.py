from django.utils import timezone
from rest_framework import status, settings
from django.db import connection
from redis import Redis
import requests
from rest_framework import generics, permissions, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.response import Response
from core.models import SiteSettings
from .serializers import SiteSettingsSerializer, ThemePreferencesSerializer


@api_view(['GET'])
def health_check(request):
    """Endpoint de santé pour le monitoring"""
    checks = {
        'database': False,
        'redis': False,
        'elasticsearch': False,
        'celery': False
    }

    # Check database
    try:
        connection.ensure_connection()
        checks['database'] = True
    except:
        pass

    # Check Redis
    try:
        redis = Redis.from_url(settings.REDIS_URL)
        redis.ping()
        checks['redis'] = True
    except:
        pass

    # Check Elasticsearch
    try:
        es_url = f"http://{settings.ELASTICSEARCH_HOSTS}/_cluster/health"
        response = requests.get(es_url, timeout=5)
        if response.status_code == 200:
            checks['elasticsearch'] = True
    except:
        pass

    status_code = status.HTTP_200_OK if all(checks.values()) else status.HTTP_503_SERVICE_UNAVAILABLE

    return Response({
        'status': 'healthy' if all(checks.values()) else 'unhealthy',
        'checks': checks,
        'timestamp': timezone.now().isoformat()
    }, status=status_code)


class SiteSettingsAPIView(generics.RetrieveUpdateAPIView):
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    serializer_class = SiteSettingsSerializer

    def get_object(self):
        return SiteSettings.load()


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def update_theme_preferences(request):
    serializer = ThemePreferencesSerializer(data=request.data)
    if serializer.is_valid():
        preferences = request.user.preferences or {}
        preferences['theme'] = serializer.validated_data['theme']

        # Mettre à jour les couleurs personnalisées si fournies
        for color_field in ['primary_color', 'secondary_color', 'accent_color']:
            if color_field in serializer.validated_data:
                preferences[color_field] = serializer.validated_data[color_field]

        request.user.preferences = preferences
        request.user.save(update_fields=['preferences'])

        return Response({'detail': 'Préférences de thème mises à jour'})

    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
