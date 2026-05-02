"""Integration API schemas."""
from .whatsapp_schemas import (
    GenerateCodeRequest,
    GenerateCodeResponse,
    VerifyCodeRequest,
    VerifyCodeResponse,
    WhatsAppUserResponse,
    UpdateNotificationsRequest,
)

__all__ = [
    "GenerateCodeRequest",
    "GenerateCodeResponse",
    "VerifyCodeRequest",
    "VerifyCodeResponse",
    "WhatsAppUserResponse",
    "UpdateNotificationsRequest",
]
