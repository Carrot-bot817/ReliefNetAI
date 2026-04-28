import logging
import re

from backend.config import settings

logger = logging.getLogger(__name__)

E164_PATTERN = re.compile(r"^\+[1-9]\d{7,14}$")


def send_sms(to_phone: str, message: str) -> str:
    if not E164_PATTERN.match(to_phone):
        logger.error("Invalid destination phone format: %s", to_phone)
        return "twilio_config_error:invalid_to_number_format"

    if not (settings.twilio_account_sid and settings.twilio_auth_token):
        logger.warning("Twilio is not configured; returning simulated status.")
        return "simulated"

    if not settings.twilio_account_sid.startswith("AC"):
        logger.error("Invalid Twilio Account SID format.")
        return "twilio_config_error:account_sid_must_start_with_AC"

    if not settings.twilio_from_number:
        logger.error("Twilio sender not configured.")
        return "twilio_config_error:missing_from_number"

    try:
        from twilio.base.exceptions import TwilioRestException
        from twilio.rest import Client
    except ModuleNotFoundError:
        logger.error("Twilio package is not installed.")
        return "twilio_not_installed"

    client = Client(settings.twilio_account_sid, settings.twilio_auth_token)
    message_kwargs = {"to": to_phone, "body": message, "from_": settings.twilio_from_number}

    try:
        sent = client.messages.create(**message_kwargs)
        logger.info("SMS sent to %s (sid=%s)", to_phone, sent.sid)
        return sent.sid
    except TwilioRestException as error:
        logger.error(
            "Twilio send failed for %s: code=%s, status=%s, msg=%s, uri=%s", 
            to_phone, error.code, getattr(error, 'status', 'N/A'), error.msg, getattr(error, 'uri', 'N/A')
        )
        if error.code == 21608:
            return "twilio_error:trial_account_unverified_destination"
        if error.code == 21211:
            return "twilio_error:invalid_destination_number"
        if error.code == 21614:
            return "twilio_error:destination_not_sms_capable"
        if error.code == 20404:
            return "twilio_error:resource_not_found_check_from_number"
        if error.code == 63038:
            return "twilio_error:daily_message_limit_exceeded"
        return f"twilio_error:{error.code or 'unknown'}_{getattr(error, 'status', 'N/A')}"
