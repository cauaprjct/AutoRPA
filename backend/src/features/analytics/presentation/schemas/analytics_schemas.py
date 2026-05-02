"""Analytics API schemas."""
from datetime import date
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class AnalyticsQueryParams(BaseModel):
    """Query parameters for analytics endpoints."""

    start_date: date = Field(..., description="Start date for analytics period")
    end_date: date = Field(..., description="End date for analytics period")
    workflow_id: Optional[UUID] = Field(None, description="Filter by specific workflow")


class ExecutionsByDayItem(BaseModel):
    """Single day execution metrics."""

    date: date
    total: int
    completed: int
    failed: int
    cancelled: int


class ExecutionsByDayResponse(BaseModel):
    """Response for executions by day endpoint."""

    data: list[ExecutionsByDayItem]
    start_date: date
    end_date: date
    workflow_id: Optional[UUID] = None


class SuccessRateResponse(BaseModel):
    """Response for success rate endpoint."""

    total_executions: int
    completed: int
    failed: int
    cancelled: int
    success_rate: float = Field(..., description="Success rate as percentage (0-100)")
    start_date: date
    end_date: date
    workflow_id: Optional[UUID] = None


class AverageDurationItem(BaseModel):
    """Average duration metrics for a workflow."""

    workflow_id: Optional[UUID]
    workflow_name: Optional[str]
    avg_duration_seconds: float
    min_duration_seconds: float
    max_duration_seconds: float
    total_executions: int


class AverageDurationResponse(BaseModel):
    """Response for average duration endpoint."""

    data: list[AverageDurationItem]
    start_date: date
    end_date: date
    workflow_id: Optional[UUID] = None


class TopWorkflowItem(BaseModel):
    """Top workflow metrics."""

    workflow_id: UUID
    workflow_name: str
    execution_count: int
    success_count: int
    failure_count: int
    success_rate: float


class TopWorkflowsResponse(BaseModel):
    """Response for top workflows endpoint."""

    data: list[TopWorkflowItem]
    start_date: date
    end_date: date
    limit: int


class FailuresByNodeTypeItem(BaseModel):
    """Failures by node type metrics."""

    node_type: str
    failure_count: int
    total_steps: int
    failure_rate: float


class FailuresByNodeTypeResponse(BaseModel):
    """Response for failures by node type endpoint."""

    data: list[FailuresByNodeTypeItem]
    start_date: date
    end_date: date
    workflow_id: Optional[UUID] = None
