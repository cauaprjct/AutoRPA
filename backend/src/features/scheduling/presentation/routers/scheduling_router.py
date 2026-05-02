"""Router for scheduled job management."""
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from ....infrastructure.persistence.database import get_db_session
from ....presentation.dependencies.auth import get_current_user
from ....features.auth.domain.entities.user import User
from ...application.dtos.scheduled_job_dto import (
    CreateScheduledJobRequest,
    ScheduledJobResponse,
    UpdateScheduledJobRequest,
    ScheduledJobListResponse,
)
from ...application.use_cases.create_scheduled_job import CreateScheduledJobUseCase
from ...application.use_cases.list_scheduled_jobs import ListScheduledJobsUseCase
from ...application.use_cases.update_scheduled_job import UpdateScheduledJobUseCase
from ...application.use_cases.delete_scheduled_job import DeleteScheduledJobUseCase
from ...infrastructure.persistence.sqlalchemy_scheduled_job_repository import SQLAlchemyScheduledJobRepository

router = APIRouter(prefix="/scheduling", tags=["scheduling"])


def get_job_repository(session: AsyncSession = Depends(get_db_session)):
    """Dependency to get the job repository."""
    return SQLAlchemyScheduledJobRepository(session)


@router.post("", response_model=ScheduledJobResponse, status_code=status.HTTP_201_CREATED)
async def create_scheduled_job(
    request: CreateScheduledJobRequest,
    current_user: User = Depends(get_current_user),
    job_repository=Depends(get_job_repository),
) -> ScheduledJobResponse:
    """Create a new scheduled job."""
    use_case = CreateScheduledJobUseCase(job_repository)
    return await use_case.execute(
        dto=request,
        tenant_id=current_user.tenant_id,
        created_by=str(current_user.id),
    )


@router.get("", response_model=ScheduledJobListResponse)
async def list_scheduled_jobs(
    status: Optional[str] = None,
    workflow_id: Optional[UUID] = None,
    current_user: User = Depends(get_current_user),
    job_repository=Depends(get_job_repository),
) -> ScheduledJobListResponse:
    """List scheduled jobs with optional filters."""
    use_case = ListScheduledJobsUseCase(job_repository)
    return await use_case.execute(
        tenant_id=current_user.tenant_id,
        status=status,
        workflow_id=workflow_id,
    )


@router.get("/{job_id}", response_model=ScheduledJobResponse)
async def get_scheduled_job(
    job_id: UUID,
    current_user: User = Depends(get_current_user),
    job_repository=Depends(get_job_repository),
) -> ScheduledJobResponse:
    """Get a specific scheduled job."""
    job = await job_repository.get_by_id(job_id)
    if not job or job.tenant_id != current_user.tenant_id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scheduled job not found",
        )
    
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


@router.patch("/{job_id}", response_model=ScheduledJobResponse)
async def update_scheduled_job(
    job_id: UUID,
    request: UpdateScheduledJobRequest,
    current_user: User = Depends(get_current_user),
    job_repository=Depends(get_job_repository),
) -> ScheduledJobResponse:
    """Update a scheduled job."""
    use_case = UpdateScheduledJobUseCase(job_repository)
    result = await use_case.execute(
        job_id=job_id,
        dto=request,
        tenant_id=current_user.tenant_id,
    )
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scheduled job not found",
        )
    return result


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_scheduled_job(
    job_id: UUID,
    current_user: User = Depends(get_current_user),
    job_repository=Depends(get_job_repository),
) -> None:
    """Delete a scheduled job."""
    use_case = DeleteScheduledJobUseCase(job_repository)
    success = await use_case.execute(
        job_id=job_id,
        tenant_id=current_user.tenant_id,
    )
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Scheduled job not found",
        )
