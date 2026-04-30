"""Update workflow use case."""

from dataclasses import dataclass
from uuid import UUID

from ...domain.repositories.workflow_repository import WorkflowRepository
from ...domain.services.workflow_validator import WorkflowValidator
from ..dtos.workflow_dto import UpdateWorkflowDTO, WorkflowResponseDTO, WorkflowNode, WorkflowEdge


class WorkflowNotFoundError(Exception):
    """Exception raised when workflow is not found."""
    pass


@dataclass
class UpdateWorkflowUseCase:
    """
    Use case for updating an existing workflow.
    """

    workflow_repository: WorkflowRepository

    async def execute(
        self,
        workflow_id: UUID,
        dto: UpdateWorkflowDTO,
    ) -> WorkflowResponseDTO:
        """
        Execute workflow update.

        Args:
            workflow_id: ID of the workflow to update
            dto: Update data transfer object with validated data

        Returns:
            WorkflowResponseDTO with updated workflow information

        Raises:
            WorkflowNotFoundError: If workflow not found
        """
        workflow = await self.workflow_repository.get_by_id(workflow_id)
        if workflow is None:
            raise WorkflowNotFoundError(f"Workflow with id {workflow_id} not found")

        workflow.update(
            name=dto.name,
            description=dto.description,
            nodes=[n.model_dump() for n in dto.nodes] if dto.nodes is not None else None,
            edges=[e.model_dump() for e in dto.edges] if dto.edges is not None else None,
            status=dto.status,
        )

        validator = WorkflowValidator()
        errors = validator.validate(workflow)
        if errors:
            from ...domain.services.workflow_validator import WorkflowValidationError
            raise WorkflowValidationError(f"Invalid workflow structure: {'; '.join(errors)}")

        updated = await self.workflow_repository.update(workflow)

        return WorkflowResponseDTO(
            id=updated.id,
            tenant_id=updated.tenant_id,
            name=updated.name,
            description=updated.description,
            status=updated.status,
            is_active=updated.is_active,
            nodes=[WorkflowNode(**n) for n in updated.nodes],
            edges=[WorkflowEdge(**e) for e in updated.edges],
            created_by=updated.created_by,
            created_at=updated.created_at,
            updated_at=updated.updated_at,
        )
