"""Workflow API schemas (Pydantic models)."""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class WorkflowNodeSchema(BaseModel):
    """Schema for a workflow node."""

    id: str = Field(..., description="Unique node identifier")
    type: str = Field(..., description="Node type")
    position: dict = Field(default_factory=dict, description="Node position")
    data: dict = Field(default_factory=dict, description="Node data")


class WorkflowEdgeSchema(BaseModel):
    """Schema for a workflow edge."""

    id: str = Field(..., description="Unique edge identifier")
    source: str = Field(..., description="Source node ID")
    target: str = Field(..., description="Target node ID")
    source_handle: Optional[str] = Field(None, description="Source handle")
    target_handle: Optional[str] = Field(None, description="Target handle")


class CreateWorkflowRequest(BaseModel):
    """Request schema for creating a workflow."""

    name: str = Field(..., min_length=1, max_length=255, description="Workflow name")
    description: Optional[str] = Field(None, description="Workflow description")
    nodes: list[WorkflowNodeSchema] = Field(default_factory=list, description="Workflow nodes")
    edges: list[WorkflowEdgeSchema] = Field(default_factory=list, description="Workflow edges")


class UpdateWorkflowRequest(BaseModel):
    """Request schema for updating a workflow."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    nodes: Optional[list[WorkflowNodeSchema]] = None
    edges: Optional[list[WorkflowEdgeSchema]] = None
    status: Optional[str] = Field(None, pattern="^(draft|active|archived)$")


class WorkflowResponse(BaseModel):
    """Response schema for a workflow."""

    id: UUID
    tenant_id: UUID
    name: str
    description: Optional[str]
    status: str
    is_active: bool
    nodes: list[WorkflowNodeSchema]
    edges: list[WorkflowEdgeSchema]
    created_by: Optional[UUID]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class WorkflowListResponse(BaseModel):
    """Response schema for listing workflows."""

    items: list[WorkflowResponse]
    total: int
