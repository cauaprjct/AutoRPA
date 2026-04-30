"""List workflows use case."""

from dataclasses import dataclass
from uuid import UUID

from ...domain.repositories.workflow_repository import WorkflowRepository
from ..dtos.workflow_dto import WorkflowResponseDTO, WorkflowNode, WorkflowEdge


@dataclass
class ListWorkflowsUseCase:
    """
    Use case for listing workflows by tenant.
    """

    workflow_repository: WorkflowRepository

    async def execute(self, tenant_id: UUID) -> list[WorkflowResponseDTO]:
        """
        List all workflows for a tenant.

        Args:
            tenant_id: Tenant ID to filter workflows

        Returns:
            List of WorkflowResponseDTO
        """
        workflows = await self.workflow_repository.list_by_tenant(tenant_id)

        return [
            WorkflowResponseDTO(
                id=w.id,
                tenant_id=w.tenant_id,
                name=w.name,
                description=w.description,
                status=w.status,
                is_active=w.is_active,
                nodes=[WorkflowNode(**n) for n in w.nodes],
                edges=[WorkflowEdge(**e) for e in w.edges],
                created_by=w.created_by,
                created_at=w.created_at,
                updated_at=w.updated_at,
            )
            for w in workflows
        ]
