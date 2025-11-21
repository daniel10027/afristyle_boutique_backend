from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from core.api.views import health_check

from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

urlpatterns = [
    path("admin/", admin.site.urls),

    # Schéma OpenAPI
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),

    # APIs des apps
    path("api/users/", include("users.api.urls")),
    path("api/catalog/", include("catalog.api.urls")),
    path("api/orders/", include("orders.api.urls")),
    path("api/payments/", include("payments.api.urls")),
    path("api/shipping/", include("shipping.api.urls")),
    path("api/marketing/", include("marketing.api.urls")),
    path("api/blog/", include("blog.api.urls")),
    path("api/analytics/", include("analytics.api.urls")),
    path("api/cms/", include("cms.api.urls")),
    path("api/notifications/", include("notifications.api.urls")),
    path("api/search/", include("search.api.urls")),

    # NOUVELLES APPS
    path("api/wishes/", include("wishes.api.urls")),
    path("api/chat/", include("chat.api.urls")),
    path("api/core/", include("core.api.urls")),

    # Health check
    path("health/", health_check, name="health-check"),
]


if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)