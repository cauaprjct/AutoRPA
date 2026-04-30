"""Execution Data Transfer Objects."""
from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class ExecutionStepDTO(BaseModel):
    """DTO for execution step."""

    id: UUID
    node_id: str
    node_type: str
    status: str
    input_data: dict
    output_data: dict
    error_message: Optional[str]
    screenshot_url: Optional[str]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    order_index: int
    created_at: datetime


class CreateExecutionDTO(BaseModel):
    """DTO for creating a new execution."""

    workflow_id: UUID = Field(..., description="ID of the workflow to execute")


class ExecutionResponseDTO(BaseModel):
    """DTO for execution response."""

    id: UUID
    workflow_id: UUID
    tenant_id: UUID
    status: str
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    error_message: Optional[str]
    output_data: dict
    created_by: Optional[UUID]
    created_at: datetime
    updated_at: datetime
    steps: list[ExecutionStepDTO]

    class Config:
        from_attributes = True


class ExecutionListItemDTO(BaseModel):
    """DTO for execution list item."""

    id: UUID
    workflow_id: UUID
    status: str
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    step_count: int
    completed_steps: int

    class Config:
        from_attributes = True
