"""Use case for listing scheduled jobs."""
from dataclasses import dataclass
from typing import Optional
from uuid import UUID

from ...domain.repositories.scheduled_job_repository import ScheduledJobRepository
from ..dtos.scheduled_job_dto import ScheduledJobListResponse, ScheduledJobResponse


@dataclass
class ListScheduledJobsUseCase:
    """List scheduled jobs for a tenant."""
    
    job_repository: ScheduledJobRepository
    
    async def execute(
        self,
        tenant_id: str,
        status: Optional[str] = None,
        workflow_id: Optional[UUID] = None,
    ) -> ScheduledJobListResponse:
        """List jobs with optional filters."""
        jobs = await self.job_repository.list_by_tenant(
            tenant_id=tenant_id,
            status=status,
            workflow_id=workflow_id,
        )
        
        items = [self._to_response(job) for job in jobs]
        return ScheduledJobListResponse(items=items, total=len(items))
    
    def _to_response(self, job) -> ScheduledJobResponse:
        """Convert entity to response DTO."""
        return ScheduledJobResponse(
            id=job.id,
            workflow_id=job.workflow_id,
            name=job.name,
            description=job.description,
            trigger_type=job.trigger_type.value,
            cron_expression=job.cron_expression,
            interval_minutes=job.interval_minutes,
            status=job.status.value,
            max_executions=job.max_executions,
            execution_count=job.execution_count,
            created_at=job.created_at,
            updated_at=job.updated_at,
            last_execution_at=job.last_execution_at,
            last_execution_id=job.last_execution_id,
        )
