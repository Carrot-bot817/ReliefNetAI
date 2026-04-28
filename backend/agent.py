import json
import logging
import re

from backend.config import settings
from backend.location import google_maps_link, haversine_km

logger = logging.getLogger(__name__)


def build_alert_message(disaster_type: str, area_label: str, instruction: str) -> str:
    return (
        f"ReliefNet alert: {disaster_type} detected near {area_label}. "
        f"{instruction}"
    )


def parse_sms(body: str) -> dict:
    loc = re.search(
        r"\bLOC\b\s*[:=]?\s*(-?\d+(?:\.\d+)?)\s*[, ]\s*(-?\d+(?:\.\d+)?)",
        body,
        re.I,
    )
    status = re.search(r"\bSTATUS\b\s*[:=]?\s*(minimum|moderate|critical)\b", body, re.I)
    if not loc or not status:
        raise ValueError("Reply format must be LOC:<latitude,longitude> STATUS:<minimum/moderate/critical>")
    normalized_status = status.group(1).lower()
    return {
        "latitude": float(loc.group(1)),
        "longitude": float(loc.group(2)),
        "status": normalized_status,
    }


def nearest_facility(connection, latitude: float, longitude: float, status: str) -> dict | None:
    facility_types = ("hospital",) if status == "moderate" else ("hospital", "shelter")
    rows = connection.execute(
        f"SELECT * FROM facilities WHERE type IN ({','.join('?' for _ in facility_types)})",
        facility_types,
    ).fetchall()
    if not rows:
        return None

    return min(
        (
            {
                **row,
                "distance_km": haversine_km(latitude, longitude, row["latitude"], row["longitude"]),
            }
            for row in rows
        ),
        key=lambda row: row["distance_km"],
    )


def deterministic_decision(connection, latitude: float, longitude: float, status: str) -> dict:
    if status == "critical":
        return {
            "priority": 100,
            "action": "rescue_required",
            "response": (
                "Critical case received. Rescue team alerted. "
                f"Stay visible if safe. Location: {google_maps_link(latitude, longitude)}"
            ),
        }

    facility = nearest_facility(connection, latitude, longitude, status)
    if not facility:
        return {
            "priority": 25,
            "action": "manual_followup",
            "response": "Report received. Officials will follow up because no nearby facility is listed.",
        }

    distance = facility["distance_km"]
    distance_text = f"{round(distance * 1000)} m" if distance < 1 else f"{distance:.2f} km"
    return {
        "priority": 50 if status == "moderate" else 10,
        "action": f"route_to_{facility['type']}",
        "response": (
            f"Proceed to {facility['name']}, about {distance_text} away. "
            f"Map: {google_maps_link(facility['latitude'], facility['longitude'])}"
        ),
    }


def ai_polish(decision: dict, status: str) -> dict:
    key = (settings.openai_api_key or "").strip()
    if not key or key.startswith("your_") or key == "sk-..." or len(key) < 20:
        return decision

    try:
        from openai import OpenAI, OpenAIError
    except ModuleNotFoundError:
        logger.warning("OpenAI client not installed; using deterministic response.")
        return decision

    try:
        client = OpenAI(
            api_key=settings.openai_api_key,
            base_url=settings.openai_base_url,
        )
        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You write concise disaster-response SMS text. Do not change the action, "
                        "priority, facility name, distance, or map link. Return JSON only."
                    ),
                },
                {
                    "role": "user",
                    "content": json.dumps({"status": status, **decision}),
                },
            ],
        )
        data = json.loads(response.choices[0].message.content)
        if "response" in data:
            decision["response"] = data["response"]
    except (json.JSONDecodeError, AttributeError, KeyError, TypeError, ValueError) as error:
        logger.warning("OpenAI response parse failed; using deterministic response: %s", error)
    except OpenAIError as error:
        logger.warning("OpenAI request failed; using deterministic response: %s", error)

    return decision


def decide(connection, latitude: float, longitude: float, status: str) -> dict:
    decision = deterministic_decision(connection, latitude, longitude, status)
    return ai_polish(decision, status)
