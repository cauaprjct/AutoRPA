"""WhatsApp API schemas."""
from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, Field


class GenerateCodeRequest(BaseModel):
    phone_number: str = Field(..., description="Phone number (format: +1234567890)")


class GenerateCodeResponse(BaseModel):
    message: str
    expires_in_minutes: int = 5


class VerifyCodeRequest(BaseModel):
    code: str = Field(..., min_length=6, max_length=6, description="6-digit code")


class VerifyCodeResponse(BaseModel):
    message: str
    verified: bool


class WhatsAppUserResponse(BaseModel):
    id: UUID
    phone_number: str
    is_verified: bool
    notifications_enabled: bool
    created_at: datetime


class UpdateNotificationsRequest(BaseModel):
    enabled: bool
