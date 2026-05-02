"""SQLAlchemy implementation of ScheduledJobRepository."""
from typing import List, Optional
from uuid import UUID
from datetime import datetime, timezone

from sqlalchemy import String, Integer, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from ....infrastructure.persistence.database import Base
from ...domain.entities.scheduled_job import ScheduledJob, JobStatus, TriggerType
from ...domain.repositories.scheduled_job_repository import ScheduledJobRepository


class ScheduledJobModel(Base):
    """SQLAlchemy model for scheduled jobs."""
    __tablename__ = "scheduled_jobs"
    
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    workflow_id: Mapped[str] = mapped_column(String(36), nullable=False)
    tenant_id: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    created_by: Mapped[str] = mapped_column(String(255), nullable=False)
    
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(String(1000), default="")
    
    trigger_type: Mapped[str] = mapped_column(String(20), nullable=False)
    cron_expression: Mapped[str] = mapped_column(String(100), default="")
    interval_minutes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    
    status: Mapped[str] = mapped_column(String(20), default="active")
    
    max_executions: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    execution_count: Mapped[int] = mapped_column(Integer, default=0)
    
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    last_execution_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    last_execution_id: Mapped[Optional[str]] = mapped_column(String(36), nullable=True)


class SQLAlchemyScheduledJobRepository(ScheduledJobRepository):
    """SQLAlchemy implementation of scheduled job repository."""
    
    def __init__(self, session: AsyncSession):
        self._session = session
    
    def _to_entity(self, model: ScheduledJobModel) -> ScheduledJob:
        """Convert model to entity."""
        return ScheduledJob(
            id=UUID(model.id),
            workflow_id=UUID(model.workflow_id),
            tenant_id=model.tenant_id,
            created_by=model.created_by,
            name=model.name,
            description=model.description,
            trigger_type=TriggerType(model.trigger_type),
            cron_expression=model.cron_expression,
            interval_minutes=model.interval_minutes,
            status=JobStatus(model.status),
            max_executions=model.max_executions,
            execution_count=model.execution_count,
            created_at=model.created_at,
            updated_at=model.updated_at,
            last_execution_at=model.last_execution_at,
            last_execution_id=UUID(model.last_execution_id) if model.last_execution_id else None,
        )
    
    def _to_model(self, entity: ScheduledJob) -> ScheduledJobModel:
        """Convert entity to model."""
        return ScheduledJobModel(
            id=str(entity.id),
            workflow_id=str(entity.workflow_id),
            tenant_id=entity.tenant_id,
            created_by=entity.created_by,
            name=entity.name,
            description=entity.description,
            trigger_type=entity.trigger_type.value,
            cron_expression=entity.cron_expression,
            interval_minutes=entity.interval_minutes,
            status=entity.status.value,
            max_executions=entity.max_executions,
            execution_count=entity.execution_count,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
            last_execution_at=entity.last_execution_at,
            last_execution_id=str(entity.last_execution_id) if entity.last_execution_id else None,
        )
    
    async def create(self, job: ScheduledJob) -> ScheduledJob:
        """Create a new scheduled job."""
        model = self._to_model(job)
        self._session.add(model)
        await self._session.commit()
        await self._session.refresh(model)
        return self._to_entity(model)
    
    async def get_by_id(self, job_id: UUID) -> Optional[ScheduledJob]:
        """Get a job by ID."""
        result = await self._session.execute(
            select(ScheduledJobModel).where(ScheduledJobModel.id == str(job_id))
        )
        model = result.scalar_one_or_none()
        return self._to_entity(model) if model else None
    
    async def list_by_tenant(
        self,
        tenant_id: str,
        status: Optional[str] = None,
        workflow_id: Optional[UUID] = None,
    ) -> List[ScheduledJob]:
        """List jobs for a tenant."""
        query = select(ScheduledJobModel).where(ScheduledJobModel.tenant_id == tenant_id)
        
        if status:
            query = query.where(ScheduledJobModel.status == status)
        if workflow_id:
            query = query.where(ScheduledJobModel.workflow_id == str(workflow_id))
        
        query = query.order_by(ScheduledJobModel.created_at.desc())
        result = await self._session.execute(query)
        return [self._to_entity(m) for m in result.scalars().all()]
    
    async def update(self, job: ScheduledJob) -> ScheduledJob:
        """Update a job."""
        model = self._to_model(job)
        merged = await self._session.merge(model)
        await self._session.commit()
        await self._session.refresh(merged)
        return self._to_entity(merged)
    
    async def delete(self, job_id: UUID) -> bool:
        """Delete a job."""
        result = await self._session.execute(
            select(ScheduledJobModel).where(ScheduledJobModel.id == str(job_id))
        )
        model = result.scalar_one_or_none()
        if model:
            await self._session.delete(model)
            await self._session.commit()
            return True
        return False
    
    async def list_active(self) -> List[ScheduledJob]:
        """List all active jobs."""
        result = await self._session.execute(
            select(ScheduledJobModel).where(ScheduledJobModel.status == "active")
        )
        return [self._to_entity(m) for m in result.scalars().all()]
