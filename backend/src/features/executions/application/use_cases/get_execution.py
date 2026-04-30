"""Get execution use case."""
from dataclasses import dataclass
from uuid import UUID

from ...domain.repositories.execution_repository import ExecutionRepository
from ..dtos.execution_dto import ExecutionResponseDTO, ExecutionStepDTO


@dataclass
class GetExecutionUseCase:
    """Use case for getting a single execution."""

    execution_repository: ExecutionRepository

    async def execute(self, execution_id: UUID) -> ExecutionResponseDTO | None:
        """Get execution by ID."""
        execution = await self.execution_repository.get_by_id(execution_id)
        if not execution:
            return None
        return ExecutionResponseDTO(
            id=execution.id,
            workflow_id=execution.workflow_id,
            tenant_id=execution.tenant_id,
            status=execution.status,
            started_at=execution.started_at,
            completed_at=execution.completed_at,
            error_message=execution.error_message,
            output_data=execution.output_data,
            created_by=execution.created_by,
            created_at=execution.created_at,
            updated_at=execution.updated_at,
            steps=[
                ExecutionStepDTO(
                    id=s.id,
                    node_id=s.node_id,
                    node_type=s.node_type,
                    status=s.status,
                    input_data=s.input_data,
                    output_data=s.output_data,
                    error_message=s.error_message,
                    screenshot_url=s.screenshot_url,
                    started_at=s.started_at,
                    completed_at=s.completed_at,
                    order_index=s.order_index,
                    created_at=s.created_at,
                )
                for s in execution.steps
            ],
        )
