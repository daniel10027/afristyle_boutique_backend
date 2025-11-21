from django.urls import path
from .views import SiteSettingsAPIView, update_theme_preferences

urlpatterns = [
    path('site-settings/', SiteSettingsAPIView.as_view(), name='site-settings'),
    path('theme-preferences/', update_theme_preferences, name='theme-preferences'),
]