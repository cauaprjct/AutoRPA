"""Integration repositories."""
from .whatsapp_user_repository import (
    WhatsAppUserRepository,
    WhatsAppVerificationCodeRepository,
)

__all__ = [
    "WhatsAppUserRepository",
    "WhatsAppVerificationCodeRepository",
]
