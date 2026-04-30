"""AI Agents API router."""
from fastapi import APIRouter, Depends

from .....presentation.dependencies.container import (
    get_generate_workflow_use_case,
    get_chat_use_case,
)
from .....presentation.middleware.auth_middleware import get_current_user
from ...application.dtos.agent_dto import (
    GenerateWorkflowRequest,
    GenerateWorkflowResponse,
    ChatRequest,
    ChatResponse,
)
from ...application.use_cases.generate_workflow import GenerateWorkflowUseCase
from ...application.use_cases.chat_agent import ChatUseCase

router = APIRouter(prefix="/ai-agents", tags=["ai-agents"])


@router.post("/generate-workflow", response_model=GenerateWorkflowResponse)
async def generate_workflow(
    request: GenerateWorkflowRequest,
    current_user=Depends(get_current_user),
    use_case: GenerateWorkflowUseCase = Depends(get_generate_workflow_use_case),
) -> GenerateWorkflowResponse:
    """Generate a workflow from a natural language prompt."""
    return await use_case.execute(request)


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    current_user=Depends(get_current_user),
    use_case: ChatUseCase = Depends(get_chat_use_case),
) -> ChatResponse:
    """Chat with AI assistant about workflows."""
    return await use_case.execute(request)
