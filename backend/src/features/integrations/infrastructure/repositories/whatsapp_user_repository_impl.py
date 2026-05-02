"""SQLAlchemy WhatsApp user repository implementation."""
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy import select, delete
from sqlalchemy.ext.asyncio import AsyncSession

from .....infrastructure.database.models import (
    WhatsAppUser as WhatsAppUserModel,
    WhatsAppVerificationCode as VerificationCodeModel,
)
from ...domain.entities import WhatsAppUser, WhatsAppVerificationCode
from ...domain.repositories import (
    WhatsAppUserRepository,
    WhatsAppVerificationCodeRepository,
)


class WhatsAppUserRepositoryImpl(WhatsAppUserRepository):
    """SQLAlchemy implementation of WhatsAppUserRepository."""

    def __init__(self, session: AsyncSession):
        self._session = session

    def _to_entity(self, model: WhatsAppUserModel) -> WhatsAppUser:
        """Convert model to entity."""
        return WhatsAppUser(
            id=model.id,
            user_id=model.user_id,
            tenant_id=model.tenant_id,
            phone_number=model.phone_number,
            is_verified=model.is_verified,
            notifications_enabled=model.notifications_enabled,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    def _to_model(self, entity: WhatsAppUser) -> WhatsAppUserModel:
        """Convert entity to model."""
        return WhatsAppUserModel(
            id=entity.id,
            user_id=entity.user_id,
            tenant_id=entity.tenant_id,
            phone_number=entity.phone_number,
            is_verified=entity.is_verified,
            notifications_enabled=entity.notifications_enabled,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

    async def get_by_id(self, whatsapp_user_id: UUID) -> Optional[WhatsAppUser]:
        result = await self._session.execute(
            select(WhatsAppUserModel).where(WhatsAppUserModel.id == whatsapp_user_id)
        )
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def get_by_user_id(self, user_id: UUID) -> Optional[WhatsAppUser]:
        result = await self._session.execute(
            select(WhatsAppUserModel).where(WhatsAppUserModel.user_id == user_id)
        )
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def get_by_phone_number(self, phone_number: str) -> Optional[WhatsAppUser]:
        result = await self._session.execute(
            select(WhatsAppUserModel).where(WhatsAppUserModel.phone_number == phone_number)
        )
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def create(self, whatsapp_user: WhatsAppUser) -> WhatsAppUser:
        model = self._to_model(whatsapp_user)
        self._session.add(model)
        await self._session.commit()
        await self._session.refresh(model)
        return self._to_entity(model)

    async def update(self, whatsapp_user: WhatsAppUser) -> WhatsAppUser:
        result = await self._session.execute(
            select(WhatsAppUserModel).where(WhatsAppUserModel.id == whatsapp_user.id)
        )
        model = result.scalar_one()
        model.is_verified = whatsapp_user.is_verified
        model.notifications_enabled = whatsapp_user.notifications_enabled
        model.updated_at = whatsapp_user.updated_at
        await self._session.commit()
        await self._session.refresh(model)
        return self._to_entity(model)

    async def delete(self, whatsapp_user_id: UUID) -> bool:
        result = await self._session.execute(
            delete(WhatsAppUserModel).where(WhatsAppUserModel.id == whatsapp_user_id)
        )
        await self._session.commit()
        return result.rowcount > 0


class WhatsAppVerificationCodeRepositoryImpl(WhatsAppVerificationCodeRepository):
    """SQLAlchemy implementation of WhatsAppVerificationCodeRepository."""

    def __init__(self, session: AsyncSession):
        self._session = session

    def _to_entity(self, model: VerificationCodeModel) -> WhatsAppVerificationCode:
        return WhatsAppVerificationCode(
            id=model.id,
            user_id=model.user_id,
            code=model.code,
            phone_number=model.phone_number,
            expires_at=model.expires_at,
            attempts=model.attempts,
            is_used=model.is_used,
            created_at=model.created_at,
        )

    def _to_model(self, entity: WhatsAppVerificationCode) -> VerificationCodeModel:
        return VerificationCodeModel(
            id=entity.id,
            user_id=entity.user_id,
            code=entity.code,
            phone_number=entity.phone_number,
            expires_at=entity.expires_at,
            attempts=entity.attempts,
            is_used=entity.is_used,
            created_at=entity.created_at,
        )

    async def get_by_id(self, code_id: UUID) -> Optional[WhatsAppVerificationCode]:
        result = await self._session.execute(
            select(VerificationCodeModel).where(VerificationCodeModel.id == code_id)
        )
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def get_by_user_id(self, user_id: UUID) -> Optional[WhatsAppVerificationCode]:
        result = await self._session.execute(
            select(VerificationCodeModel)
            .where(VerificationCodeModel.user_id == user_id)
            .order_by(VerificationCodeModel.created_at.desc())
        )
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None

    async def create(self, code: WhatsAppVerificationCode) -> WhatsAppVerificationCode:
        model = self._to_model(code)
        self._session.add(model)
        await self._session.commit()
        await self._session.refresh(model)
        return self._to_entity(model)

    async def update(self, code: WhatsAppVerificationCode) -> WhatsAppVerificationCode:
        result = await self._session.execute(
            select(VerificationCodeModel).where(VerificationCodeModel.id == code.id)
        )
        model = result.scalar_one()
        model.attempts = code.attempts
        model.is_used = code.is_used
        await self._session.commit()
        await self._session.refresh(model)
        return self._to_entity(model)

    async def delete_expired(self) -> int:
        now = datetime.now(timezone.utc)
        result = await self._session.execute(
            delete(VerificationCodeModel).where(VerificationCodeModel.expires_at < now)
        )
        await self._session.commit()
        return result.rowcount
