import requests


FLOOD_24H_RAIN_MM = 80
FLOOD_HOURLY_RAIN_MM = 30
CYCLONE_WIND_SPEED_KMH = 62
CYCLONE_WIND_GUST_KMH = 89


def fetch_weather(latitude: float, longitude: float, forecast_hours: int = 24) -> dict:
    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": latitude,
            "longitude": longitude,
            "hourly": "precipitation,wind_speed_10m,wind_gusts_10m",
            "forecast_hours": forecast_hours,
            "wind_speed_unit": "kmh",
            "precipitation_unit": "mm",
        },
        timeout=15,
    )
    response.raise_for_status()
    return response.json()


def detect_disaster_risk(weather: dict) -> dict:
    hourly = weather.get("hourly", {})
    precipitation = [value or 0 for value in hourly.get("precipitation", [])]
    wind_speed = [value or 0 for value in hourly.get("wind_speed_10m", [])]
    wind_gusts = [value or 0 for value in hourly.get("wind_gusts_10m", [])]

    total_rain = round(sum(precipitation), 2)
    max_hourly_rain = round(max(precipitation, default=0), 2)
    max_wind_speed = round(max(wind_speed, default=0), 2)
    max_wind_gust = round(max(wind_gusts, default=0), 2)

    flood_detected = total_rain >= FLOOD_24H_RAIN_MM or max_hourly_rain >= FLOOD_HOURLY_RAIN_MM
    cyclone_detected = max_wind_speed >= CYCLONE_WIND_SPEED_KMH or max_wind_gust >= CYCLONE_WIND_GUST_KMH

    if cyclone_detected:
        disaster_type = "Cyclone"
        reason = f"wind speed {max_wind_speed} km/h, gusts {max_wind_gust} km/h"
    elif flood_detected:
        disaster_type = "Flood"
        reason = f"rainfall {total_rain} mm/24h, peak {max_hourly_rain} mm/h"
    else:
        disaster_type = None
        reason = "no flood or cyclone threshold crossed"

    return {
        "detected": disaster_type is not None,
        "disaster_type": disaster_type,
        "reason": reason,
        "metrics": {
            "total_rain_mm": total_rain,
            "max_hourly_rain_mm": max_hourly_rain,
            "max_wind_speed_kmh": max_wind_speed,
            "max_wind_gust_kmh": max_wind_gust,
        },
        "thresholds": {
            "flood_24h_rain_mm": FLOOD_24H_RAIN_MM,
            "flood_hourly_rain_mm": FLOOD_HOURLY_RAIN_MM,
            "cyclone_wind_speed_kmh": CYCLONE_WIND_SPEED_KMH,
            "cyclone_wind_gust_kmh": CYCLONE_WIND_GUST_KMH,
        },
    }
