"""Twilio WhatsApp client for sending messages."""
import logging
from typing import Optional
from twilio.rest import Client
from twilio.base.exceptions import TwilioRestException

from ..config.settings import settings

logger = logging.getLogger(__name__)


class TwilioWhatsAppClient:
    """Client for sending WhatsApp messages via Twilio."""

    def __init__(self):
        """Initialize Twilio client."""
        if not settings.whatsapp_enabled:
            logger.warning("WhatsApp integration is not configured")
            self._client = None
            return

        try:
            self._client = Client(
                settings.twilio_account_sid,
                settings.twilio_auth_token
            )
            self._from_number = settings.twilio_whatsapp_number
            logger.info("Twilio WhatsApp client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Twilio client: {e}")
            self._client = None

    @property
    def is_enabled(self) -> bool:
        """Check if WhatsApp integration is enabled and configured."""
        return self._client is not None

    async def send_message(
        self,
        to: str,
        body: str,
    ) -> Optional[str]:
        """
        Send a WhatsApp message.

        Args:
            to: Recipient phone number (format: whatsapp:+1234567890)
            body: Message text

        Returns:
            Message SID if successful, None otherwise
        """
        if not self.is_enabled:
            logger.warning("WhatsApp is not enabled, cannot send message")
            return None

        # Ensure phone number has whatsapp: prefix
        if not to.startswith("whatsapp:"):
            to = f"whatsapp:{to}"

        try:
            message = self._client.messages.create(
                from_=self._from_number,
                to=to,
                body=body
            )
            logger.info(
                f"WhatsApp message sent successfully",
                extra={
                    "message_sid": message.sid,
                    "to": to,
                    "status": message.status,
                }
            )
            return message.sid

        except TwilioRestException as e:
            logger.error(
                f"Twilio API error: {e.msg}",
                extra={
                    "error_code": e.code,
                    "status": e.status,
                    "to": to,
                }
            )
            return None
        except Exception as e:
            logger.error(f"Failed to send WhatsApp message: {e}", exc_info=e)
            return None

    async def send_template(
        self,
        to: str,
        template_sid: str,
        content_variables: Optional[dict] = None,
    ) -> Optional[str]:
        """
        Send a WhatsApp template message.

        Args:
            to: Recipient phone number
            template_sid: Twilio Content Template SID
            content_variables: Variables for template substitution

        Returns:
            Message SID if successful, None otherwise
        """
        if not self.is_enabled:
            logger.warning("WhatsApp is not enabled, cannot send template")
            return None

        if not to.startswith("whatsapp:"):
            to = f"whatsapp:{to}"

        try:
            message = self._client.messages.create(
                from_=self._from_number,
                to=to,
                content_sid=template_sid,
                content_variables=content_variables or {}
            )
            logger.info(
                f"WhatsApp template sent successfully",
                extra={
                    "message_sid": message.sid,
                    "to": to,
                    "template_sid": template_sid,
                }
            )
            return message.sid

        except TwilioRestException as e:
            logger.error(
                f"Twilio template error: {e.msg}",
                extra={
                    "error_code": e.code,
                    "to": to,
                    "template_sid": template_sid,
                }
            )
            return None
        except Exception as e:
            logger.error(f"Failed to send template: {e}", exc_info=e)
            return None


# Global instance
_twilio_client: Optional[TwilioWhatsAppClient] = None


def get_twilio_client() -> TwilioWhatsAppClient:
    """Get or create Twilio WhatsApp client singleton."""
    global _twilio_client
    if _twilio_client is None:
        _twilio_client = TwilioWhatsAppClient()
    return _twilio_client
