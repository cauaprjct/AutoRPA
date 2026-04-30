"""Get workflow by ID use case."""

from dataclasses import dataclass
from uuid import UUID

from ...domain.repositories.workflow_repository import WorkflowRepository
from ..dtos.workflow_dto import WorkflowResponseDTO, WorkflowNode, WorkflowEdge


class WorkflowNotFoundError(Exception):
    """Exception raised when workflow is not found."""
    pass


@dataclass
class GetWorkflowUseCase:
    """
    Use case for retrieving a single workflow by ID.
    """

    workflow_repository: WorkflowRepository

    async def execute(self, workflow_id: UUID, tenant_id: UUID) -> WorkflowResponseDTO:
        """
        Retrieve a workflow by ID, verifying tenant ownership.

        Args:
            workflow_id: ID of the workflow to retrieve
            tenant_id: Tenant ID for ownership verification

        Returns:
            WorkflowResponseDTO with workflow information

        Raises:
            WorkflowNotFoundError: If workflow not found or belongs to different tenant
        """
        workflow = await self.workflow_repository.get_by_id(workflow_id)
        if workflow is None:
            raise WorkflowNotFoundError(f"Workflow with id {workflow_id} not found")

        if not workflow.belongs_to_tenant(tenant_id):
            raise WorkflowNotFoundError(f"Workflow with id {workflow_id} not found")

        return WorkflowResponseDTO(
            id=workflow.id,
            tenant_id=workflow.tenant_id,
            name=workflow.name,
            description=workflow.description,
            status=workflow.status,
            is_active=workflow.is_active,
            nodes=[WorkflowNode(**n) for n in workflow.nodes],
            edges=[WorkflowEdge(**e) for e in workflow.edges],
            created_by=workflow.created_by,
            created_at=workflow.created_at,
            updated_at=workflow.updated_at,
        )
