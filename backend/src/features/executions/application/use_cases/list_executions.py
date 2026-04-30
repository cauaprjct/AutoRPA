"""List executions use case."""
from dataclasses import dataclass
from uuid import UUID

from ...domain.repositories.execution_repository import ExecutionRepository
from ..dtos.execution_dto import ExecutionListItemDTO


@dataclass
class ListExecutionsUseCase:
    """Use case for listing executions."""

    execution_repository: ExecutionRepository

    async def execute(
        self,
        tenant_id: UUID,
        workflow_id: UUID | None = None,
    ) -> list[ExecutionListItemDTO]:
        """List executions for a tenant or workflow."""
        if workflow_id:
            executions = await self.execution_repository.list_by_workflow(workflow_id)
        else:
            executions = await self.execution_repository.list_by_tenant(tenant_id)

        return [
            ExecutionListItemDTO(
                id=e.id,
                workflow_id=e.workflow_id,
                status=e.status,
                started_at=e.started_at,
                completed_at=e.completed_at,
                created_at=e.created_at,
                updated_at=e.updated_at,
                step_count=len(e.steps),
                completed_steps=sum(1 for s in e.steps if s.status in ("completed", "failed")),
            )
            for e in executions
        ]
