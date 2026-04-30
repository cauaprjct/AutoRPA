"""Create execution use case."""
from dataclasses import dataclass
from uuid import UUID

from ...domain.entities.execution import ExecutionRun
from ...domain.repositories.execution_repository import ExecutionRepository
from ..dtos.execution_dto import CreateExecutionDTO, ExecutionResponseDTO


class ExecutionCreationError(Exception):
    """Exception raised when execution creation fails."""
    pass


@dataclass
class CreateExecutionUseCase:
    """Use case for creating a new execution run."""

    execution_repository: ExecutionRepository

    async def execute(
        self,
        dto: CreateExecutionDTO,
        tenant_id: UUID,
        created_by: UUID | None = None,
    ) -> ExecutionResponseDTO:
        """Create a new execution for a workflow."""
        execution = ExecutionRun.create(
            workflow_id=dto.workflow_id,
            tenant_id=tenant_id,
            created_by=created_by,
        )
        created = await self.execution_repository.create(execution)
        return ExecutionResponseDTO(**self._to_dict(created))

    def _to_dict(self, execution: ExecutionRun) -> dict:
        return {
            "id": execution.id,
            "workflow_id": execution.workflow_id,
            "tenant_id": execution.tenant_id,
            "status": execution.status,
            "started_at": execution.started_at,
            "completed_at": execution.completed_at,
            "error_message": execution.error_message,
            "output_data": execution.output_data,
            "created_by": execution.created_by,
            "created_at": execution.created_at,
            "updated_at": execution.updated_at,
            "steps": [
                {
                    "id": s.id,
                    "node_id": s.node_id,
                    "node_type": s.node_type,
                    "status": s.status,
                    "input_data": s.input_data,
                    "output_data": s.output_data,
                    "error_message": s.error_message,
                    "screenshot_url": s.screenshot_url,
                    "started_at": s.started_at,
                    "completed_at": s.completed_at,
                    "order_index": s.order_index,
                    "created_at": s.created_at,
                }
                for s in execution.steps
            ],
        }
