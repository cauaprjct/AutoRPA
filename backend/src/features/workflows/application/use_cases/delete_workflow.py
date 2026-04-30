"""Delete workflow use case."""

from dataclasses import dataclass
from uuid import UUID

from ...domain.repositories.workflow_repository import WorkflowRepository


@dataclass
class DeleteWorkflowUseCase:
    """
    Use case for deleting a workflow.
    """

    workflow_repository: WorkflowRepository

    async def execute(self, workflow_id: UUID) -> bool:
        """
        Delete a workflow.

        Args:
            workflow_id: ID of the workflow to delete

        Returns:
            True if deleted, False if not found
        """
        return await self.workflow_repository.delete(workflow_id)
