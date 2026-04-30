"""Create workflow use case."""

from dataclasses import dataclass
from uuid import UUID

from ...domain.entities.workflow import Workflow
from ...domain.repositories.workflow_repository import WorkflowRepository
from ...domain.services.workflow_validator import WorkflowValidator
from ..dtos.workflow_dto import CreateWorkflowDTO, WorkflowResponseDTO, WorkflowNode, WorkflowEdge


class WorkflowCreationError(Exception):
    """Exception raised when workflow creation fails."""
    pass


@dataclass
class CreateWorkflowUseCase:
    """
    Use case for creating a new workflow.
    """

    workflow_repository: WorkflowRepository

    async def execute(
        self,
        dto: CreateWorkflowDTO,
        tenant_id: UUID,
        created_by: UUID,
    ) -> WorkflowResponseDTO:
        """
        Execute workflow creation.

        Args:
            dto: Creation data transfer object with validated data
            tenant_id: Tenant ID the workflow belongs to
            created_by: User ID who created the workflow

        Returns:
            WorkflowResponseDTO with created workflow information
        """
        workflow = Workflow.create(
            tenant_id=tenant_id,
            name=dto.name,
            description=dto.description,
            created_by=created_by,
            nodes=[node.model_dump() for node in dto.nodes],
            edges=[edge.model_dump() for edge in dto.edges],
        )

        validator = WorkflowValidator()
        errors = validator.validate(workflow)
        if errors:
            raise WorkflowCreationError(f"Invalid workflow structure: {'; '.join(errors)}")

        created = await self.workflow_repository.create(workflow)

        return WorkflowResponseDTO(
            id=created.id,
            tenant_id=created.tenant_id,
            name=created.name,
            description=created.description,
            status=created.status,
            is_active=created.is_active,
            nodes=[WorkflowNode(**n) for n in created.nodes],
            edges=[WorkflowEdge(**e) for e in created.edges],
            created_by=created.created_by,
            created_at=created.created_at,
            updated_at=created.updated_at,
        )
