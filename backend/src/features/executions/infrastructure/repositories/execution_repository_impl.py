"""SQLAlchemy execution repository implementation."""
from typing import Optional
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from .....infrastructure.database.models import ExecutionRun as ExecutionModel, ExecutionStep as StepModel
from .....infrastructure.database.base_repository import TenantIsolatedRepository
from ....workflows.domain.entities.workflow import Workflow
from ...domain.entities.execution import ExecutionRun, ExecutionStep
from ...domain.repositories.execution_repository import ExecutionRepository


class ExecutionRepositoryImpl(ExecutionRepository, TenantIsolatedRepository[ExecutionModel]):
    """SQLAlchemy implementation of ExecutionRepository."""

    def __init__(self, session: AsyncSession):
        TenantIsolatedRepository.__init__(self, session, ExecutionModel)
        self._session = session

    def _to_entity(self, model: ExecutionModel) -> ExecutionRun:
        """Convert SQLAlchemy model to domain entity."""
        steps = []
        if model.steps:
            steps = [self._step_to_entity(step) for step in model.steps]

        return ExecutionRun(
            id=model.id,
            workflow_id=model.workflow_id,
            tenant_id=model.tenant_id,
            status=model.status,
            started_at=model.started_at,
            completed_at=model.completed_at,
            error_message=model.error_message,
            output_data=model.output_data or {},
            created_by=model.created_by,
            created_at=model.created_at,
            updated_at=model.updated_at,
            steps=steps,
        )

    def _step_to_entity(self, model: StepModel) -> ExecutionStep:
        """Convert step model to entity."""
        return ExecutionStep(
            id=model.id,
            execution_id=model.execution_id,
            node_id=model.node_id,
            node_type=model.node_type,
            status=model.status,
            input_data=model.input_data or {},
            output_data=model.output_data or {},
            error_message=model.error_message,
            screenshot_url=model.screenshot_url,
            started_at=model.started_at,
            completed_at=model.completed_at,
            order_index=model.order_index,
            created_at=model.created_at,
        )

    def _to_model(self, entity: ExecutionRun) -> ExecutionModel:
        """Convert domain entity to SQLAlchemy model."""
        model = ExecutionModel(
            id=entity.id,
            workflow_id=entity.workflow_id,
            tenant_id=entity.tenant_id,
            status=entity.status,
            started_at=entity.started_at,
            completed_at=entity.completed_at,
            error_message=entity.error_message,
            output_data=entity.output_data,
            created_by=entity.created_by,
            created_at=entity.created_at,
            updated_at=entity.updated_at,
        )
        return model

    def _step_to_model(self, entity: ExecutionStep) -> StepModel:
        """Convert step entity to model."""
        return StepModel(
            id=entity.id,
            execution_id=entity.execution_id,
            node_id=entity.node_id,
            node_type=entity.node_type,
            status=entity.status,
            input_data=entity.input_data,
            output_data=entity.output_data,
            error_message=entity.error_message,
            screenshot_url=entity.screenshot_url,
            started_at=entity.started_at,
            completed_at=entity.completed_at,
            order_index=entity.order_index,
            created_at=entity.created_at,
        )

    async def get_by_id(self, execution_id: UUID) -> Optional[ExecutionRun]:
        """Get an execution by its ID with steps."""
        result = await self._session.execute(
            select(ExecutionModel)
            .where(ExecutionModel.id == execution_id)
            .options(selectinload(ExecutionModel.steps))
        )
        model = result.scalar_one_or_none()
        if not model:
            return None
        return self._to_entity(model)

    async def list_by_workflow(self, workflow_id: UUID) -> list[ExecutionRun]:
        """List all executions for a workflow."""
        result = await self._session.execute(
            select(ExecutionModel)
            .where(ExecutionModel.workflow_id == workflow_id)
            .options(selectinload(ExecutionModel.steps))
            .order_by(ExecutionModel.created_at.desc())
        )
        return [self._to_entity(model) for model in result.scalars().all()]

    async def list_by_tenant(self, tenant_id: UUID) -> list[ExecutionRun]:
        """List all executions for a tenant."""
        result = await self._session.execute(
            select(ExecutionModel)
            .where(ExecutionModel.tenant_id == tenant_id)
            .options(selectinload(ExecutionModel.steps))
            .order_by(ExecutionModel.created_at.desc())
        )
        return [self._to_entity(model) for model in result.scalars().all()]

    async def create(self, execution: ExecutionRun) -> ExecutionRun:
        """Create a new execution with steps."""
        model = self._to_model(execution)
        self._session.add(model)
        await self._session.flush()

        for step in execution.steps:
            step_model = self._step_to_model(step)
            self._session.add(step_model)

        await self._session.commit()
        return execution

    async def update(self, execution: ExecutionRun) -> ExecutionRun:
        """Update an existing execution."""
        result = await self._session.execute(
            select(ExecutionModel)
            .where(ExecutionModel.id == execution.id)
            .options(selectinload(ExecutionModel.steps))
        )
        model = result.scalar_one()

        model.status = execution.status
        model.started_at = execution.started_at
        model.completed_at = execution.completed_at
        model.error_message = execution.error_message
        model.output_data = execution.output_data
        model.updated_at = execution.updated_at

        for step in execution.steps:
            step_result = await self._session.execute(
                select(StepModel).where(StepModel.id == step.id)
            )
            step_model = step_result.scalar_one_or_none()
            if step_model is None:
                self._session.add(self._step_to_model(step))
                continue
            step_model.status = step.status
            step_model.output_data = step.output_data
            step_model.error_message = step.error_message
            step_model.screenshot_url = step.screenshot_url
            step_model.started_at = step.started_at
            step_model.completed_at = step.completed_at

        await self._session.commit()
        return execution

    async def delete(self, execution_id: UUID) -> bool:
        """Delete an execution by ID."""
        result = await self._session.execute(
            select(ExecutionModel).where(ExecutionModel.id == execution_id)
        )
        model = result.scalar_one_or_none()
        if not model:
            return False
        await self._session.delete(model)
        await self._session.commit()
        return True
