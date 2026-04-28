import os
from dataclasses import dataclass
from pathlib import Path


def _env_bool(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


try:
    from dotenv import load_dotenv

    load_dotenv()
except ModuleNotFoundError:
    env_path = Path(".env")
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


@dataclass(frozen=True)
class Settings:
    openai_api_key: str | None = os.getenv("OPENAI_API_KEY")
    openai_base_url: str | None = os.getenv("OPENAI_BASE_URL")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-5.2")
    google_maps_api_key: str | None = os.getenv("GOOGLE_MAPS_API_KEY")
    twilio_account_sid: str | None = os.getenv("TWILIO_ACCOUNT_SID")
    twilio_auth_token: str | None = os.getenv("TWILIO_AUTH_TOKEN")
    twilio_from_number: str | None = os.getenv("TWILIO_FROM_NUMBER")
    twilio_validate_signature: bool = _env_bool("TWILIO_VALIDATE_SIGNATURE", False)
    db_path: str = os.getenv("RELIEFNET_DB", "reliefnet.sqlite3")
    weather_agent_enabled: bool = _env_bool("WEATHER_AGENT_ENABLED", True)
    weather_agent_poll_seconds: int = int(os.getenv("WEATHER_AGENT_POLL_SECONDS", "300"))
    weather_monitor_latitude: float = float(os.getenv("WEATHER_MONITOR_LATITUDE", "12.9716"))
    weather_monitor_longitude: float = float(os.getenv("WEATHER_MONITOR_LONGITUDE", "77.5946"))
    weather_monitor_radius_km: float = float(os.getenv("WEATHER_MONITOR_RADIUS_KM", "8"))
    weather_monitor_forecast_hours: int = int(os.getenv("WEATHER_MONITOR_FORECAST_HOURS", "24"))
    weather_alert_cooldown_minutes: int = int(os.getenv("WEATHER_ALERT_COOLDOWN_MINUTES", "60"))


settings = Settings()
