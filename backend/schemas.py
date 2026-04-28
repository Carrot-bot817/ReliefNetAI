from pydantic import BaseModel


class DisasterIn(BaseModel):
    disaster_type: str
    latitude: float
    longitude: float
    pincode: str | None = None
    radius_km: float = 8
    instruction: str


class SmsIn(BaseModel):
    from_phone: str
    body: str


class ReportIn(BaseModel):
    phone: str
    location: str
    status: str


class WeatherCheckIn(BaseModel):
    latitude: float
    longitude: float
    radius_km: float = 8
    forecast_hours: int = 24
    auto_broadcast: bool = True
