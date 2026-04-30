"""AI Agent DTOs."""
from typing import Optional
from pydantic import BaseModel, Field


class GenerateWorkflowRequest(BaseModel):
    """Request to generate a workflow from natural language."""
    prompt: str = Field(..., min_length=10, description="Natural language description of the workflow")
    target_url: Optional[str] = Field(None, description="Optional target URL for the automation")


class GeneratedNode(BaseModel):
    id: str
    type: str
    position: dict
    data: dict


class GeneratedEdge(BaseModel):
    id: str
    source: str
    target: str


class GenerateWorkflowResponse(BaseModel):
    """Response containing generated workflow nodes/edges."""
    name: str
    description: str
    nodes: list[GeneratedNode]
    edges: list[GeneratedEdge]
    explanation: str


class ChatMessage(BaseModel):
    role: str  # 'user' or 'assistant'
    content: str


class ChatRequest(BaseModel):
    """Request for chat interaction."""
    messages: list[ChatMessage]
    workflow_context: Optional[dict] = None


class ChatResponse(BaseModel):
    """Response from AI chat."""
    message: str
    suggestions: list[str] = []
