import json
import logging
import os
import requests
from twilio.rest import Client

logger = logging.getLogger(__name__)


class WhatsAppNotifier:
    def __init__(self, config: dict):
        self.enabled = config.get("enabled", False)
        self.provider = config.get("provider", "twilio")
        self.client = None

        if self.enabled and self.provider == "twilio":
            self.account_sid = config.get("account_sid") or os.getenv("TWILIO_ACCOUNT_SID")
            self.auth_token = config.get("auth_token") or os.getenv("TWILIO_AUTH_TOKEN")
            self.from_number = config.get("from_number") or os.getenv("WHATSAPP_FROM")
            self.to_number = config.get("to_number") or os.getenv("WHATSAPP_TO")
            self.content_sid = config.get("content_sid")
            self.content_variables = config.get("content_variables")
            if not all([self.account_sid, self.auth_token, self.from_number, self.to_number]):
                raise ValueError("Twilio WhatsApp configuration is incomplete.")
            self.client = Client(self.account_sid, self.auth_token)

        if self.enabled and self.provider == "meta":
            self.access_token = config.get("access_token") or os.getenv("META_WHATSAPP_ACCESS_TOKEN")
            self.phone_number_id = config.get("phone_number_id") or os.getenv("META_PHONE_NUMBER_ID")
            self.to_number = config.get("to_number") or os.getenv("WHATSAPP_TO")
            self.api_version = config.get("api_version", "v16.0")
            if not all([self.access_token, self.phone_number_id, self.to_number]):
                raise ValueError("Meta WhatsApp Business API configuration is incomplete.")
            self.endpoint = f"https://graph.facebook.com/{self.api_version}/{self.phone_number_id}/messages"
            self.headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json",
            }

    def send_message(self, body: str):
        if not self.enabled:
            logger.info("WhatsApp notifier is disabled. Skipping send.")
            return

        if self.provider == "twilio":
            logger.info("Sending WhatsApp alert via Twilio...")
            kwargs = {
                "from_": self.from_number,
                "to": self.to_number,
            }
            if self.content_sid:
                kwargs["content_sid"] = self.content_sid
                if self.content_variables is not None:
                    kwargs["content_variables"] = (
                        json.dumps(self.content_variables)
                        if isinstance(self.content_variables, dict)
                        else self.content_variables
                    )
            else:
                kwargs["body"] = body

            message = self.client.messages.create(**kwargs)
            logger.info("Sent WhatsApp message %s", getattr(message, "sid", "<no-sid>"))
            return message

        if self.provider == "meta":
            logger.info("Sending WhatsApp alert via Meta WhatsApp Business API...")
            payload = {
                "messaging_product": "whatsapp",
                "to": self.to_number,
                "type": "text",
                "text": {
                    "body": body,
                },
            }
            response = requests.post(self.endpoint, headers=self.headers, json=payload, timeout=20)
            try:
                response.raise_for_status()
            except requests.RequestException as exc:
                logger.error("Meta WhatsApp send failed: %s", exc)
                logger.debug("Response status: %s, body: %s", response.status_code, response.text)
                raise
            result = response.json()
            logger.info("Sent WhatsApp message via Meta: %s", json.dumps(result))
            return result

        logger.error("Unsupported WhatsApp provider: %s", self.provider)
        return None
