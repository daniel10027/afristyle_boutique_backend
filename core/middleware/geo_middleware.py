from django.utils.deprecation import MiddlewareMixin
from core.utils.geo import normalize_coordinates


class GeoLocationMiddleware(MiddlewareMixin):
    def process_request(self, request):
        if request.user.is_authenticated:
            # Récupérer la localisation depuis l'IP ou le frontend
            lat = request.headers.get('X-User-Latitude')
            lon = request.headers.get('X-User-Longitude')

            if lat and lon:
                coords = normalize_coordinates(lat, lon)
                if coords:
                    request.user.location = f"POINT({coords[1]} {coords[0]})"
                    request.user.save(update_fields=['location'])