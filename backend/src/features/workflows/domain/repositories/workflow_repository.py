"""Workflow repository interface."""
from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from ..entities.workflow import Workflow


class WorkflowRepository(ABC):
    """
    Abstract repository for Workflow entities.

    This interface defines the contract for workflow data access,
    following the Repository pattern from Domain-Driven Design.
    """

    @abstractmethod
    async def get_by_id(self, workflow_id: UUID) -> Optional[Workflow]:
        """Get a workflow by its ID."""
        pass

    @abstractmethod
    async def list_by_tenant(self, tenant_id: UUID) -> list[Workflow]:
        """List all workflows for a tenant."""
        pass

    @abstractmethod
    async def create(self, workflow: Workflow) -> Workflow:
        """Create a new workflow."""
        pass

    @abstractmethod
    async def update(self, workflow: Workflow) -> Workflow:
        """Update an existing workflow."""
        pass

    @abstractmethod
    async def delete(self, workflow_id: UUID) -> bool:
        """Delete a workflow by ID."""
        pass
