import hashlib
import logging
import xml.etree.ElementTree as ET
from typing import List, Dict, Optional

import requests

logger = logging.getLogger(__name__)

# NDMA RSS Feed
NDMA_FEED_URL = "https://sachet.ndma.gov.in/cap_public_website/rss/rss_india.xml"


def fetch_ndma_alerts() -> List[Dict]:
    """
    Fetch alerts from NDMA RSS feed
    """
    try:
        response = requests.get(NDMA_FEED_URL, timeout=10)
        response.raise_for_status()

        root = ET.fromstring(response.content)
        alerts = []

        for item in root.findall(".//item"):
            title = item.findtext("title", default="Unknown Alert")
            description = item.findtext("description", default="")
            pub_date = item.findtext("pubDate", default="")

            # unique alert ID
            alert_id = hashlib.md5(
                f"{title}-{pub_date}".encode()
            ).hexdigest()

            alerts.append({
                "id": alert_id,
                "title": title,
                "description": description,
                "pub_date": pub_date
            })

        logger.info("Fetched %s NDMA alerts", len(alerts))
        return alerts

    except Exception as e:
        logger.error("Failed to fetch NDMA alerts: %s", e)
        return []


def classify_disaster(title: str, description: str) -> Optional[str]:
    """
    Identify disaster type from alert content
    """
    text = f"{title} {description}".lower()

    if "flood" in text:
        return "Flood"

    elif "cyclone" in text:
        return "Cyclone"

    elif "earthquake" in text:
        return "Earthquake"

    elif "landslide" in text:
        return "Landslide"

    elif "fire" in text:
        return "Fire"

    elif "tsunami" in text:
        return "Tsunami"

    elif "heavy rain" in text:
        return "Flood"

    elif "storm" in text:
        return "Storm"

    elif "cloudburst" in text:
        return "Flood"

    elif "heatwave" in text:
        return "Heatwave"

    elif "building collapse" in text:
        return "Building Collapse"

    # Ignore irrelevant alerts
    return None


def is_relevant_region(
    alert_text: str,
    target_region: str = "Karnataka"
) -> bool:
    """
    Check whether alert belongs to your target region
    """

    if not alert_text:
        return False

    return target_region.lower() in alert_text.lower()