import requests
from django.conf import settings


class GeocodingService:
    @staticmethod
    def geocode_address(address: str):
        if settings.GEOCODING_SERVICE == "google":
            return GeocodingService._google_geocode(address)
        else:
            return GeocodingService._openstreetmap_geocode(address)

    @staticmethod
    def _google_geocode(address: str):
        api_key = settings.GOOGLE_MAPS_API_KEY
        url = f"https://maps.googleapis.com/maps/api/geocode/json"
        params = {
            'address': address,
            'key': api_key,
            'region': 'ci'  # Côte d'Ivoire
        }
        response = requests.get(url, params=params)
        data = response.json()

        if data['status'] == 'OK' and data['results']:
            location = data['results'][0]['geometry']['location']
            return {
                'lat': location['lat'],
                'lng': location['lng'],
                'formatted_address': data['results'][0]['formatted_address']
            }
        return None