"""DTOs for scheduled job operations."""
from datetime import datetime
from typing import Optional, List
from uuid import UUID
from pydantic import BaseModel, Field


class CreateScheduledJobRequest(BaseModel):
    """Request to create a scheduled job."""
    workflow_id: UUID
    name: str = Field(..., min_length=1, max_length=200)
    description: str = ""
    trigger_type: str = "cron"  # cron, interval, date
    cron_expression: str = ""  # e.g., "0 9 * * MON"
    interval_minutes: Optional[int] = None
    max_executions: Optional[int] = None


class ScheduledJobResponse(BaseModel):
    """Response for a scheduled job."""
    id: UUID
    workflow_id: UUID
    name: str
    description: str
    trigger_type: str
    cron_expression: str
    interval_minutes: Optional[int]
    status: str
    max_executions: Optional[int]
    execution_count: int
    created_at: datetime
    updated_at: datetime
    last_execution_at: Optional[datetime]
    last_execution_id: Optional[UUID]


class UpdateScheduledJobRequest(BaseModel):
    """Request to update a scheduled job."""
    name: Optional[str] = None
    description: Optional[str] = None
    cron_expression: Optional[str] = None
    interval_minutes: Optional[int] = None
    status: Optional[str] = None  # active, paused, disabled
    max_executions: Optional[int] = None


class ScheduledJobListResponse(BaseModel):
    """Response for listing scheduled jobs."""
    items: List[ScheduledJobResponse]
    total: int
