"""Use case for updating a scheduled job."""
from dataclasses import dataclass
from uuid import UUID

from ...domain.entities.scheduled_job import JobStatus
from ...domain.repositories.scheduled_job_repository import ScheduledJobRepository
from ..dtos.scheduled_job_dto import UpdateScheduledJobRequest, ScheduledJobResponse


@dataclass
class UpdateScheduledJobUseCase:
    """Update an existing scheduled job."""
    
    job_repository: ScheduledJobRepository
    
    async def execute(
        self,
        job_id: UUID,
        dto: UpdateScheduledJobRequest,
        tenant_id: str,
    ) -> Optional[ScheduledJobResponse]:
        """Update a job if it exists and belongs to the tenant."""
        job = await self.job_repository.get_by_id(job_id)
        if not job or job.tenant_id != tenant_id:
            return None
        
        # Update fields
        if dto.name is not None:
            job.name = dto.name
        if dto.description is not None:
            job.description = dto.description
        if dto.cron_expression is not None:
            job.cron_expression = dto.cron_expression
        if dto.interval_minutes is not None:
            job.interval_minutes = dto.interval_minutes
        if dto.max_executions is not None:
            job.max_executions = dto.max_executions
        if dto.status is not None:
            if dto.status == "active":
                job.resume()
            elif dto.status == "paused":
                job.pause()
            elif dto.status == "disabled":
                job.disable()
        
        updated = await self.job_repository.update(job)
        return self._to_response(updated)
    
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
