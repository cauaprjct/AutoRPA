"""Use case for creating a scheduled job."""
from dataclasses import dataclass
from uuid import UUID

from ...domain.entities.scheduled_job import ScheduledJob, TriggerType
from ...domain.repositories.scheduled_job_repository import ScheduledJobRepository
from ..dtos.scheduled_job_dto import CreateScheduledJobRequest, ScheduledJobResponse


@dataclass
class CreateScheduledJobUseCase:
    """Create a new scheduled job for automatic workflow execution."""
    
    job_repository: ScheduledJobRepository
    
    async def execute(
        self,
        dto: CreateScheduledJobRequest,
        tenant_id: str,
        created_by: str,
    ) -> ScheduledJobResponse:
        """Create and persist a new scheduled job."""
        job = ScheduledJob.create(
            workflow_id=dto.workflow_id,
            tenant_id=tenant_id,
            created_by=created_by,
            name=dto.name,
            trigger_type=TriggerType(dto.trigger_type),
            cron_expression=dto.cron_expression,
            interval_minutes=dto.interval_minutes,
            description=dto.description,
            max_executions=dto.max_executions,
        )
        
        created = await self.job_repository.create(job)
        return self._to_response(created)
    
    def _to_response(self, job: ScheduledJob) -> ScheduledJobResponse:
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
