"""WhatsApp user repository interface."""
from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from ..entities import WhatsAppUser, WhatsAppVerificationCode


class WhatsAppUserRepository(ABC):
    """Repository interface for WhatsApp users."""

    @abstractmethod
    async def get_by_id(self, whatsapp_user_id: UUID) -> Optional[WhatsAppUser]:
        """Get WhatsApp user by ID."""
        pass

    @abstractmethod
    async def get_by_user_id(self, user_id: UUID) -> Optional[WhatsAppUser]:
        """Get WhatsApp user by user ID."""
        pass

    @abstractmethod
    async def get_by_phone_number(self, phone_number: str) -> Optional[WhatsAppUser]:
        """Get WhatsApp user by phone number."""
        pass

    @abstractmethod
    async def create(self, whatsapp_user: WhatsAppUser) -> WhatsAppUser:
        """Create a new WhatsApp user."""
        pass

    @abstractmethod
    async def update(self, whatsapp_user: WhatsAppUser) -> WhatsAppUser:
        """Update an existing WhatsApp user."""
        pass

    @abstractmethod
    async def delete(self, whatsapp_user_id: UUID) -> bool:
        """Delete a WhatsApp user."""
        pass


class WhatsAppVerificationCodeRepository(ABC):
    """Repository interface for WhatsApp verification codes."""

    @abstractmethod
    async def get_by_id(self, code_id: UUID) -> Optional[WhatsAppVerificationCode]:
        """Get verification code by ID."""
        pass

    @abstractmethod
    async def get_by_user_id(self, user_id: UUID) -> Optional[WhatsAppVerificationCode]:
        """Get latest verification code for user."""
        pass

    @abstractmethod
    async def create(self, code: WhatsAppVerificationCode) -> WhatsAppVerificationCode:
        """Create a new verification code."""
        pass

    @abstractmethod
    async def update(self, code: WhatsAppVerificationCode) -> WhatsAppVerificationCode:
        """Update a verification code."""
        pass

    @abstractmethod
    async def delete_expired(self) -> int:
        """Delete expired verification codes."""
        pass
