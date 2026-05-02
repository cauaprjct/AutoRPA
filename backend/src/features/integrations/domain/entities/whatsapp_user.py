"""WhatsApp user domain entities."""
from dataclasses import dataclass
from datetime import datetime, timezone, timedelta
from typing import Optional
from uuid import UUID, uuid4
import secrets


@dataclass
class WhatsAppUser:
    """WhatsApp user entity linking phone number to user account."""

    id: UUID
    user_id: UUID
    tenant_id: UUID
    phone_number: str  # Format: +1234567890
    is_verified: bool
    notifications_enabled: bool
    created_at: datetime
    updated_at: datetime

    @staticmethod
    def create(
        user_id: UUID,
        tenant_id: UUID,
        phone_number: str,
    ) -> "WhatsAppUser":
        """Create a new WhatsApp user."""
        now = datetime.now(timezone.utc)
        return WhatsAppUser(
            id=uuid4(),
            user_id=user_id,
            tenant_id=tenant_id,
            phone_number=phone_number,
            is_verified=False,
            notifications_enabled=True,
            created_at=now,
            updated_at=now,
        )

    def verify(self) -> None:
        """Mark phone number as verified."""
        self.is_verified = True
        self.updated_at = datetime.now(timezone.utc)

    def enable_notifications(self) -> None:
        """Enable WhatsApp notifications."""
        self.notifications_enabled = True
        self.updated_at = datetime.now(timezone.utc)

    def disable_notifications(self) -> None:
        """Disable WhatsApp notifications."""
        self.notifications_enabled = False
        self.updated_at = datetime.now(timezone.utc)


@dataclass
class WhatsAppVerificationCode:
    """Verification code for linking WhatsApp account."""

    id: UUID
    user_id: UUID
    code: str  # 6-digit code
    phone_number: str
    expires_at: datetime
    attempts: int
    is_used: bool
    created_at: datetime

    @staticmethod
    def create(
        user_id: UUID,
        phone_number: str,
        expiry_minutes: int = 5,
    ) -> "WhatsAppVerificationCode":
        """Create a new verification code."""
        now = datetime.now(timezone.utc)
        code = "".join([str(secrets.randbelow(10)) for _ in range(6)])
        
        return WhatsAppVerificationCode(
            id=uuid4(),
            user_id=user_id,
            code=code,
            phone_number=phone_number,
            expires_at=now + timedelta(minutes=expiry_minutes),
            attempts=0,
            is_used=False,
            created_at=now,
        )

    @property
    def is_expired(self) -> bool:
        """Check if code has expired."""
        return datetime.now(timezone.utc) > self.expires_at

    @property
    def is_valid(self) -> bool:
        """Check if code is still valid."""
        return not self.is_expired and not self.is_used and self.attempts < 3

    def increment_attempts(self) -> None:
        """Increment verification attempts."""
        self.attempts += 1

    def mark_as_used(self) -> None:
        """Mark code as used."""
        self.is_used = True
