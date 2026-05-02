"""Repository interface for scheduled jobs."""
from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from ..entities.scheduled_job import ScheduledJob


class ScheduledJobRepository(ABC):
    """Abstract repository for scheduled jobs."""
    
    @abstractmethod
    async def create(self, job: ScheduledJob) -> ScheduledJob:
        """Create a new scheduled job."""
        pass
    
    @abstractmethod
    async def get_by_id(self, job_id: UUID) -> Optional[ScheduledJob]:
        """Get a job by ID."""
        pass
    
    @abstractmethod
    async def list_by_tenant(
        self, 
        tenant_id: str,
        status: Optional[str] = None,
        workflow_id: Optional[UUID] = None,
    ) -> List[ScheduledJob]:
        """List jobs for a tenant with optional filters."""
        pass
    
    @abstractmethod
    async def update(self, job: ScheduledJob) -> ScheduledJob:
        """Update a job."""
        pass
    
    @abstractmethod
    async def delete(self, job_id: UUID) -> bool:
        """Delete a job."""
        pass
    
    @abstractmethod
    async def list_active(self) -> List[ScheduledJob]:
        """List all active jobs (for scheduler service)."""
        pass
