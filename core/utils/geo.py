from __future__ import annotations

from typing import Optional, Tuple


def normalize_coordinates(
    latitude: float | str,
    longitude: float | str,
) -> Optional[Tuple[float, float]]:
    """
    Normalise les coordonnées fournies (latitude, longitude) en floats.

    Retourne (lat, lon) ou None si invalide.
    """
    try:
        lat = float(latitude)
        lon = float(longitude)
    except (TypeError, ValueError):
        return None

    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return None

    return lat, lon
