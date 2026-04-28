import asyncio
import html
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
import requests

from backend.agent import build_alert_message, decide, parse_sms
from backend.config import settings
from backend.database import db, init_db, seed_demo_data
from backend.location import haversine_km, reverse_geocode_pincode
from backend.schemas import DisasterIn, ReportIn, SmsIn, WeatherCheckIn
from backend.sms import send_sms
from backend.weather import detect_disaster_risk, fetch_weather
from backend.government_alerts import (
    fetch_ndma_alerts,
    classify_disaster,
    is_relevant_region
)

logger = logging.getLogger(__name__)


def log_activity(event_type: str, summary: str, details: str = None) -> None:
    """Write an entry to the activity_log table so the frontend can display it."""
    try:
        with db() as connection:
            connection.execute(
                "INSERT INTO activity_log (event_type, summary, details) VALUES (?, ?, ?)",
                (event_type, summary, details),
            )
    except Exception:
        logger.debug("Could not write activity log entry", exc_info=True)


def _weather_event_key(disaster_type: str, latitude: float, longitude: float) -> str:
    return f"{disaster_type}:{round(latitude, 2)}:{round(longitude, 2)}"


def _is_weather_event_in_cooldown(event_key: str) -> bool:
    with db() as connection:
        found = connection.execute(
            """
            SELECT 1
            FROM agent_events
            WHERE event_key = ?
              AND created_at >= datetime('now', ?)
            LIMIT 1
            """,
            (event_key, f"-{settings.weather_alert_cooldown_minutes} minutes"),
        ).fetchone()
    return found is not None


def _record_weather_event(
    *,
    event_key: str,
    disaster_type: str,
    reason: str,
    latitude: float,
    longitude: float,
    radius_km: float,
) -> None:
    with db() as connection:
        connection.execute(
            """
            REPLACE INTO agent_events
            (event_key, disaster_type, reason, latitude, longitude, radius_km)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (event_key, disaster_type, reason, latitude, longitude, radius_km),
        )


def broadcast_disaster(payload: DisasterIn) -> dict:
    pincode = reverse_geocode_pincode(payload.latitude, payload.longitude, payload.pincode)
    message = build_alert_message(payload.disaster_type, pincode, payload.instruction)

    with db() as connection:
        cursor = connection.execute(
            "INSERT INTO disasters (type, latitude, longitude, pincode) VALUES (?, ?, ?, ?)",
            (payload.disaster_type, payload.latitude, payload.longitude, pincode),
        )
        disaster_id = cursor.lastrowid
        all_citizens = connection.execute("SELECT name, phone, latitude, longitude FROM citizens").fetchall()

        targets = []
        for citizen in all_citizens:
            distance_km = haversine_km(
                payload.latitude,
                payload.longitude,
                citizen["latitude"],
                citizen["longitude"],
            )
            if distance_km <= payload.radius_km:
                targets.append({**citizen, "distance_km": round(distance_km, 2)})

        sent_alerts = []
        for target in targets:
            provider_status = send_sms(target["phone"], message)
            connection.execute(
                """
                INSERT INTO alerts (disaster_id, name, phone, message, provider_status)
                VALUES (?, ?, ?, ?, ?)
                """,
                (disaster_id, target["name"], target["phone"], message, provider_status),
            )
            sent_alerts.append({**target, "message": message, "provider_status": provider_status})

    logger.info(
        "Broadcasted %s alert at lat=%s lon=%s radius=%skm to %s recipients",
        payload.disaster_type,
        payload.latitude,
        payload.longitude,
        payload.radius_km,
        len(sent_alerts),
    )
    log_activity(
        "broadcast",
        f"{payload.disaster_type} alert sent to {len(sent_alerts)} citizens",
        f"Location: ({payload.latitude}, {payload.longitude}), Radius: {payload.radius_km} km",
    )
    return {"pincode": pincode, "radius_km": payload.radius_km, "alerts": sent_alerts}


def evaluate_weather(payload: WeatherCheckIn, *, trigger: str) -> dict:
    weather = fetch_weather(payload.latitude, payload.longitude, payload.forecast_hours)
    risk = detect_disaster_risk(weather)
    result = {"risk": risk, "broadcast": None, "trigger": trigger}

    if not (risk["detected"] and payload.auto_broadcast):
        return result

    event_key = _weather_event_key(risk["disaster_type"], payload.latitude, payload.longitude)
    if trigger == "agent" and _is_weather_event_in_cooldown(event_key):
        logger.info("Weather risk is in cooldown; skipping repeat broadcast (%s)", event_key)
        result["broadcast_skipped"] = "cooldown_active"
        return result

    result["broadcast"] = broadcast_disaster(
        DisasterIn(
            disaster_type=risk["disaster_type"],
            latitude=payload.latitude,
            longitude=payload.longitude,
            radius_km=payload.radius_km,
            instruction=(
                f"Weather risk detected: {risk['reason']}. Are you safe? "
                "Reply LOC:<latitude,longitude> STATUS:<minimum/moderate/critical>"
            ),
        )
    )

    if trigger == "agent":
        _record_weather_event(
            event_key=event_key,
            disaster_type=risk["disaster_type"],
            reason=risk["reason"],
            latitude=payload.latitude,
            longitude=payload.longitude,
            radius_km=payload.radius_km,
        )

    return result


def process_inbound_sms(payload: SmsIn, *, send_reply: bool = True) -> dict:
    """Parse an inbound SMS, store the report, decide on action, and optionally send a reply.

    When the request originates from a Twilio webhook, set ``send_reply=False``
    so the reply is delivered via TwiML instead of a separate API call (avoids
    duplicate messages to the citizen).
    """
    try:
        parsed = parse_sms(payload.body)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    with db() as connection:
        citizen = connection.execute(
            "SELECT name, phone FROM citizens WHERE phone = ?",
            (payload.from_phone,),
        ).fetchone()
        decision = decide(connection, parsed["latitude"], parsed["longitude"], parsed["status"])
        connection.execute(
            """
            INSERT INTO reports (name, phone, latitude, longitude, status, action, response, priority)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                citizen["name"] if citizen else None,
                payload.from_phone,
                parsed["latitude"],
                parsed["longitude"],
                parsed["status"],
                decision["action"],
                decision["response"],
                decision["priority"],
            ),
        )

    if send_reply:
        provider_status = send_sms(payload.from_phone, decision["response"])
    else:
        provider_status = "via_twiml"
    logger.info("Processed inbound SMS for %s -> %s", payload.from_phone, decision["action"])
    citizen_name = citizen["name"] if citizen else "Unknown"
    log_activity(
        "sms_inbound",
        f"Received {parsed['status']} report from {citizen_name} ({payload.from_phone})",
        f"Action: {decision['action']}, Location: ({parsed['latitude']}, {parsed['longitude']})",
    )
    return {
        "name": citizen["name"] if citizen else None,
        "phone": payload.from_phone,
        **parsed,
        **decision,
        "provider_status": provider_status,
    }

async def government_alert_loop(stop_event: asyncio.Event) -> None:
    while not stop_event.is_set():
        try:
            alerts = fetch_ndma_alerts()

            with db() as connection:
                for alert in alerts:
                    existing = connection.execute(
                        "SELECT * FROM government_alerts WHERE alert_id = ?",
                        (alert["id"],)
                    ).fetchone()

                    if existing:
                        continue

                    disaster_type = classify_disaster( 
                        alert["title"],
                        alert["description"]
                    )
                    if disaster_type is None:
                     continue

                    connection.execute(
                        '''
                        INSERT INTO government_alerts
                        (alert_id, title, description, disaster_type)
                        VALUES (?, ?, ?, ?)
                        ''',
                        (
                            alert["id"],
                            alert["title"],
                            alert["description"],
                            disaster_type
                        )
                    )

                    connection.execute(
                        '''
                        INSERT INTO activity_log
                        (event_type, summary, details)
                        VALUES (?, ?, ?)
                        ''',
                        (
                            "government_alert",
                            f"NDMA issued {disaster_type}",
                            alert["description"]
                        )
                    )

                    if is_relevant_region(alert["description"]):
                        logger.info(
                            "Government alert triggered ReliefNet broadcast: %s",
                            disaster_type
                        )

                        # reuse your existing broadcast function
                        broadcast_disaster(
                            DisasterIn(
                                disaster_type=disaster_type,
                                latitude=12.9716,
                                longitude=77.5946,
                                radius_km=8,
                                instruction="Official government alert issued. Reply with your status."
                            )
                        )

        except Exception as e:
            logger.error("Government alert loop error: %s", e)

        await asyncio.sleep(300)  # every 5 minutes


async def weather_agent_loop(stop_event: asyncio.Event) -> None:
    payload = WeatherCheckIn(
        latitude=settings.weather_monitor_latitude,
        longitude=settings.weather_monitor_longitude,
        radius_km=settings.weather_monitor_radius_km,
        forecast_hours=settings.weather_monitor_forecast_hours,
        auto_broadcast=True,
    )
    logger.info(
        "Weather agent active: every %ss at lat=%s lon=%s radius=%skm",
        settings.weather_agent_poll_seconds,
        payload.latitude,
        payload.longitude,
        payload.radius_km,
    )

    cycle_count = 0
    while not stop_event.is_set():
        cycle_count += 1
        try:
            logger.info(f"[CYCLE {cycle_count}] Checking weather at {payload.latitude}, {payload.longitude}...")
            result = evaluate_weather(payload, trigger="agent")
            
            metrics = result["risk"]["metrics"]
            if result["risk"]["detected"]:
                logger.warning(f"[CYCLE {cycle_count}] DISASTER DETECTED: {result['risk']['disaster_type']} - {result['risk']['reason']}")
                log_activity(
                    "weather_alert",
                    f"DISASTER DETECTED: {result['risk']['disaster_type']}",
                    f"{result['risk']['reason']} | Rain: {metrics['total_rain_mm']}mm, Wind: {metrics['max_wind_speed_kmh']}km/h",
                )
            else:
                logger.info(f"[CYCLE {cycle_count}] No threats. Metrics: {metrics}")
                if cycle_count % 6 == 1:
                    log_activity(
                        "weather_check",
                        f"Weather check #{cycle_count}: All clear",
                        f"Rain: {metrics['total_rain_mm']}mm, Wind: {metrics['max_wind_speed_kmh']}km/h, Gusts: {metrics['max_wind_gust_kmh']}km/h",
                    )

            if result.get("broadcast"):
                alert_count = len(result["broadcast"].get("alerts", []))
                logger.warning(f"[CYCLE {cycle_count}] BROADCAST SENT to {alert_count} citizens")

        except (requests.RequestException, ValueError, RuntimeError) as error:
            logger.exception(f"[CYCLE {cycle_count}] Weather agent cycle failed: {error}")
            log_activity("weather_error", f"Weather check failed: {error}")

        try:
            await asyncio.wait_for(stop_event.wait(), timeout=settings.weather_agent_poll_seconds)
        except asyncio.TimeoutError:
            continue


@asynccontextmanager
async def lifespan(_: FastAPI):
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
    init_db()
    seed_demo_data()

    stop_event = asyncio.Event()
    task: asyncio.Task | None = None
    if settings.weather_agent_enabled:
        task = asyncio.create_task(weather_agent_loop(stop_event))
    asyncio.create_task(government_alert_loop(stop_event))

    try:
        yield
    finally:
        if task:
            stop_event.set()
            await task


app = FastAPI(title="ReliefNet API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root() -> dict:
    return {"status": "ReliefNet API running", "version": "1.0.0"}


@app.get("/health")
def health() -> dict:
    return {"ok": True}


@app.get("/agent/status")
def agent_status() -> dict:
    with db() as connection:
        recent_events = connection.execute(
            """
            SELECT disaster_type, reason, latitude, longitude, radius_km, created_at
            FROM agent_events
            ORDER BY created_at DESC
            LIMIT 10
            """
        ).fetchall()
    return {
        "enabled": settings.weather_agent_enabled,
        "poll_seconds": settings.weather_agent_poll_seconds,
        "monitor": {
            "latitude": settings.weather_monitor_latitude,
            "longitude": settings.weather_monitor_longitude,
            "radius_km": settings.weather_monitor_radius_km,
            "forecast_hours": settings.weather_monitor_forecast_hours,
            "cooldown_minutes": settings.weather_alert_cooldown_minutes,
        },
        "recent_events": recent_events,
    }


@app.get("/citizens")
def citizens() -> list[dict]:
    with db() as connection:
        return connection.execute("SELECT name, phone, latitude, longitude FROM citizens ORDER BY name").fetchall()


@app.get("/facilities")
def facilities() -> list[dict]:
    with db() as connection:
        return connection.execute("SELECT name, type, latitude, longitude, pincode FROM facilities ORDER BY name").fetchall()


@app.get("/alerts")
def alerts() -> list[dict]:
    with db() as connection:
        return connection.execute("SELECT * FROM alerts ORDER BY created_at DESC").fetchall()


@app.get("/alerts/delivery-report")
def delivery_report() -> dict:
    """Return a summary of alert delivery statuses, grouped by success/failure."""
    with db() as connection:
        alerts_list = connection.execute("SELECT * FROM alerts ORDER BY created_at DESC").fetchall()
    
    report = {
        "total": len(alerts_list),
        "success": [],
        "failed": [],
        "other": []
    }
    for alert in alerts_list:
        status = alert["provider_status"]
        if status.startswith("SM") or status.startswith("MM"):
            report["success"].append(alert)
        elif "error" in status:
            report["failed"].append(alert)
        else:
            report["other"].append(alert)
    return report


@app.get("/reports")
def reports() -> list[dict]:
    with db() as connection:
        return connection.execute("SELECT * FROM reports ORDER BY priority DESC, created_at DESC").fetchall()


@app.get("/activity")
def activity(limit: int = 50) -> list[dict]:
    """Return recent activity log entries for the frontend live feed."""
    with db() as connection:
        return connection.execute(
            "SELECT id, event_type, summary, details, created_at FROM activity_log ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()


@app.post("/disasters")
def create_disaster(payload: DisasterIn) -> dict:
    return broadcast_disaster(payload)


@app.post("/weather/check")
def check_weather(payload: WeatherCheckIn) -> dict:
    try:
        return evaluate_weather(payload, trigger="manual")
    except requests.RequestException as error:
        logger.exception("Weather provider request failed: %s", error)
        raise HTTPException(status_code=502, detail="Weather provider request failed.") from error


@app.post("/sms/inbound")
async def inbound_sms(request: Request):
    """Handle inbound SMS from Twilio webhooks (form-data) or direct JSON API calls.

    Twilio sends ``application/x-www-form-urlencoded`` with fields ``From`` and
    ``Body``.  Direct callers send JSON ``{"from_phone": ..., "body": ...}``.

    For Twilio requests the response is TwiML XML so Twilio delivers the reply
    as an SMS.  For direct API calls the response is JSON and a separate SMS is
    sent via the Twilio REST API.
    """
    content_type = request.headers.get("content-type", "")
    is_twilio = "form" in content_type or "urlencoded" in content_type

    if is_twilio:
        # --- Twilio webhook (form-encoded) ---
        form = await request.form()
        form_dict = dict(form)
        from_phone = form_dict.get("From", "")
        body_text = form_dict.get("Body", "")

        if settings.twilio_validate_signature:
            signature = request.headers.get("X-Twilio-Signature")
            if not signature:
                raise HTTPException(status_code=403, detail="Missing Twilio signature header.")
            try:
                from twilio.request_validator import RequestValidator
            except ModuleNotFoundError as error:
                raise HTTPException(
                    status_code=500,
                    detail="Twilio package is required for signature validation.",
                ) from error
            validator = RequestValidator(settings.twilio_auth_token or "")
            if not validator.validate(str(request.url), form_dict, signature):
                raise HTTPException(status_code=403, detail="Invalid Twilio signature.")
    else:
        # --- Direct JSON API call ---
        data = await request.json()
        from_phone = data.get("from_phone", "")
        body_text = data.get("body", "")

    # Handle manual curl testing where a literal '+' is parsed as a space in form-data
    if from_phone and from_phone.startswith(" "):
        from_phone = "+" + from_phone[1:]
        
    if not (from_phone and body_text):
        raise HTTPException(status_code=400, detail="Missing SMS payload fields.")

    payload = SmsIn(from_phone=from_phone, body=body_text)
    result = process_inbound_sms(payload, send_reply=not is_twilio)

    if is_twilio:
        # Return TwiML so Twilio delivers the reply as an SMS
        safe_text = html.escape(result.get("response", ""))
        twiml = (
            '<?xml version="1.0" encoding="UTF-8"?>'
            f"<Response><Message>{safe_text}</Message></Response>"
        )
        return Response(content=twiml, media_type="application/xml")

    return result


@app.post("/reports/from-form")
def report_from_form(payload: ReportIn) -> dict:
    body = f"LOC:{payload.location} STATUS:{payload.status}"
    return process_inbound_sms(SmsIn(from_phone=payload.phone, body=body))


@app.post("/citizen/report")
def citizen_report(payload: dict):
    with db() as connection:
        decision = decide(
            connection,
            payload["latitude"],
            payload["longitude"],
            payload["status"]
        )

        connection.execute(
            """
            INSERT INTO reports
            (name, phone, latitude, longitude, status, action, response, priority)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                payload["name"],
                payload["phone"],
                payload["latitude"],
                payload["longitude"],
                payload["status"],
                decision["action"],
                decision["response"],
                decision["priority"]
            )
        )

        return {
            "message": decision["response"]
        }


@app.get("/missing-persons")
def get_missing_persons():
    with db() as connection:
        rows = connection.execute(
            "SELECT * FROM missing_persons ORDER BY created_at DESC"
        ).fetchall()
        return rows


@app.post("/missing-persons")
def create_missing_person(payload: dict):
    with db() as connection:
        connection.execute(
            """
            INSERT INTO missing_persons
            (person_name, age, location_found, description)
            VALUES (?, ?, ?, ?)
            """,
            (
                payload.get("person_name"),
                payload.get("age"),
                payload["location_found"],
                payload.get("description")
            )
        )

        return {
            "message": "Missing person announcement created successfully"
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
