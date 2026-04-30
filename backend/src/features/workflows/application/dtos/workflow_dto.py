"""
Workflow Data Transfer Objects (DTOs).

These DTOs are used for data validation and transfer between layers.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field


class WorkflowNode(BaseModel):
    """Workflow node definition."""

    id: str = Field(..., description="Unique node identifier")
    type: str = Field(..., description="Node type (start, click, type, extract, decision, end)")
    position: dict = Field(default_factory=dict, description="Node position in UI")
    data: dict = Field(default_factory=dict, description="Node configuration data")


class WorkflowEdge(BaseModel):
    """Workflow edge definition (connection between nodes)."""

    id: str = Field(..., description="Unique edge identifier")
    source: str = Field(..., description="Source node ID")
    target: str = Field(..., description="Target node ID")
    source_handle: Optional[str] = Field(None, description="Source connection handle")
    target_handle: Optional[str] = Field(None, description="Target connection handle")


class CreateWorkflowDTO(BaseModel):
    """DTO for creating a new workflow."""

    name: str = Field(..., min_length=1, max_length=255, description="Workflow name")
    description: Optional[str] = Field(None, description="Workflow description")
    nodes: list[WorkflowNode] = Field(default_factory=list, description="Workflow nodes")
    edges: list[WorkflowEdge] = Field(default_factory=list, description="Workflow edges")


class UpdateWorkflowDTO(BaseModel):
    """DTO for updating an existing workflow."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    nodes: Optional[list[WorkflowNode]] = None
    edges: Optional[list[WorkflowEdge]] = None
    status: Optional[str] = Field(None, pattern="^(draft|active|archived)$")


class WorkflowResponseDTO(BaseModel):
    """DTO for workflow response."""

    id: UUID
    tenant_id: UUID
    name: str
    description: Optional[str]
    status: str
    is_active: bool
    nodes: list[WorkflowNode]
    edges: list[WorkflowEdge]
    created_by: Optional[UUID]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
