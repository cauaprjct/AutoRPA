"""Execution repository interface."""
from abc import ABC, abstractmethod
from typing import Optional
from uuid import UUID

from ..entities.execution import ExecutionRun


class ExecutionRepository(ABC):
    """Abstract repository for ExecutionRun entities."""

    @abstractmethod
    async def get_by_id(self, execution_id: UUID) -> Optional[ExecutionRun]:
        """Get an execution by its ID."""
        pass

    @abstractmethod
    async def list_by_workflow(self, workflow_id: UUID) -> list[ExecutionRun]:
        """List all executions for a workflow."""
        pass

    @abstractmethod
    async def list_by_tenant(self, tenant_id: UUID) -> list[ExecutionRun]:
        """List all executions for a tenant."""
        pass

    @abstractmethod
    async def create(self, execution: ExecutionRun) -> ExecutionRun:
        """Create a new execution."""
        pass

    @abstractmethod
    async def update(self, execution: ExecutionRun) -> ExecutionRun:
        """Update an existing execution."""
        pass

    @abstractmethod
    async def delete(self, execution_id: UUID) -> bool:
        """Delete an execution by ID."""
        pass
