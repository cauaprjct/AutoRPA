"""Cancel execution use case."""
from dataclasses import dataclass
from uuid import UUID

from ...domain.repositories.execution_repository import ExecutionRepository


@dataclass
class CancelExecutionUseCase:
    """Use case for cancelling an execution."""

    execution_repository: ExecutionRepository

    async def execute(self, execution_id: UUID) -> bool:
        """Cancel an execution."""
        execution = await self.execution_repository.get_by_id(execution_id)
        if not execution or execution.is_finished:
            return False
        execution.cancel()
        await self.execution_repository.update(execution)
        return True
