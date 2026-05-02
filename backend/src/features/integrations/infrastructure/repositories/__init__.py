"""Integration repository implementations."""
from .whatsapp_user_repository_impl import (
    WhatsAppUserRepositoryImpl,
    WhatsAppVerificationCodeRepositoryImpl,
)

__all__ = [
    "WhatsAppUserRepositoryImpl",
    "WhatsAppVerificationCodeRepositoryImpl",
]
