"""Workflow repository implementation (adapter)."""

from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from ...domain.entities.workflow import Workflow as WorkflowEntity
from ...domain.repositories.workflow_repository import WorkflowRepository
from .....infrastructure.database.models import Workflow as WorkflowModel
from .....infrastructure.database.base_repository import TenantIsolatedRepository


class WorkflowRepositoryImpl(WorkflowRepository, TenantIsolatedRepository[WorkflowModel]):
    """
    SQLAlchemy implementation of WorkflowRepository with automatic tenant isolation.
    """

    def __init__(self, session: AsyncSession):
        TenantIsolatedRepository.__init__(self, session, WorkflowModel)
        self._session = session

    def _to_entity(self, model: WorkflowModel) -> WorkflowEntity:
        """Convert SQLAlchemy model to domain entity."""
        return WorkflowEntity(
            id=model.id,
            tenant_id=model.tenant_id,
            name=model.name,
            description=model.description,
            is_active=model.is_active,
            status=model.status,
            nodes=model.nodes or [],
            edges=model.edges or [],
            created_by=model.created_by,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )

    def _to_model(self, entity: WorkflowEntity) -> WorkflowModel:
        """Convert domain entity to SQLAlchemy model."""
        return WorkflowModel(
            id=entity.id,
            tenant_id=entity.tenant_id,
            name=entity.name,
            description=entity.description,
            is_active=entity.is_active,
            status=entity.status,
            nodes=entity.nodes,
            edges=entity.edges,
            created_by=entity.created_by,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )

    async def get_by_id(self, workflow_id: UUID) -> Optional[WorkflowEntity]:
        """Get a workflow by its ID (without tenant filter for now)."""
        result = await self._session.execute(
            select(WorkflowModel).where(WorkflowModel.id == workflow_id)
        )
        model = result.scalar_one_or_none()
        if model is None:
            return None
        return self._to_entity(model)

    async def list_by_tenant(self, tenant_id: UUID) -> list[WorkflowEntity]:
        """List all workflows for a tenant."""
        result = await self._session.execute(
            select(WorkflowModel)
            .where(WorkflowModel.tenant_id == tenant_id)
            .order_by(WorkflowModel.created_at.desc())
        )
        models = result.scalars().all()
        return [self._to_entity(m) for m in models]

    async def create(self, workflow: WorkflowEntity) -> WorkflowEntity:
        """Create a new workflow."""
        model = self._to_model(workflow)
        self._session.add(model)
        await self._session.flush()
        await self._session.refresh(model)
        return self._to_entity(model)

    async def update(self, workflow: WorkflowEntity) -> WorkflowEntity:
        """Update an existing workflow."""
        result = await self._session.execute(
            select(WorkflowModel).where(WorkflowModel.id == workflow.id)
        )
        model = result.scalar_one_or_none()
        if model is None:
            raise ValueError(f"Workflow with id {workflow.id} not found")

        model.name = workflow.name
        model.description = workflow.description
        model.is_active = workflow.is_active
        model.status = workflow.status
        model.nodes = workflow.nodes
        model.edges = workflow.edges
        model.updated_at = workflow.updated_at

        await self._session.flush()
        await self._session.refresh(model)
        return self._to_entity(model)

    async def delete(self, workflow_id: UUID) -> bool:
        """Delete a workflow by ID."""
        result = await self._session.execute(
            select(WorkflowModel).where(WorkflowModel.id == workflow_id)
        )
        model = result.scalar_one_or_none()
        if model is None:
            return False

        await self._session.delete(model)
        await self._session.flush()
        return True
