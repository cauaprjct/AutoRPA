"""Use case for deleting a scheduled job."""
from dataclasses import dataclass
from uuid import UUID

from ...domain.repositories.scheduled_job_repository import ScheduledJobRepository


@dataclass
class DeleteScheduledJobUseCase:
    """Delete a scheduled job."""
    
    job_repository: ScheduledJobRepository
    
    async def execute(
        self,
        job_id: UUID,
        tenant_id: str,
    ) -> bool:
        """Delete a job if it exists and belongs to the tenant."""
        job = await self.job_repository.get_by_id(job_id)
        if not job or job.tenant_id != tenant_id:
            return False
        
        return await self.job_repository.delete(job_id)
