import math

import requests

from backend.config import settings

PINCODE_NEIGHBORS = {
    "560001": ["560001", "560008", "560034"],
    "560008": ["560008", "560001", "560034"],
    "560034": ["560034", "560001", "560008"],
    "110001": ["110001"],
    "400001": ["400001"],
}


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    radius = 6371
    d_lat = math.radians(lat2 - lat1)
    d_lng = math.radians(lng2 - lng1)
    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(d_lng / 2) ** 2
    )
    return 2 * radius * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def reverse_geocode_pincode(latitude: float, longitude: float, fallback: str | None = None) -> str:
    if settings.google_maps_api_key:
        response = requests.get(
            "https://maps.googleapis.com/maps/api/geocode/json",
            params={"latlng": f"{latitude},{longitude}", "key": settings.google_maps_api_key},
            timeout=10,
        )
        response.raise_for_status()
        for result in response.json().get("results", []):
            for component in result.get("address_components", []):
                if "postal_code" in component.get("types", []):
                    return component["long_name"]

    return fallback or "560001"


def affected_pincodes(pincode: str) -> list[str]:
    return PINCODE_NEIGHBORS.get(pincode, [pincode])


def google_maps_link(latitude: float, longitude: float) -> str:
    return f"https://www.google.com/maps?q={latitude},{longitude}"
