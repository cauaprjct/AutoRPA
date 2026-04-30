"""Chat with AI use case."""
from dataclasses import dataclass

from ...infrastructure.services.ai_agent_service import AIAgentService
from ..dtos.agent_dto import ChatRequest, ChatResponse


@dataclass
class ChatUseCase:
    """Chat with AI about workflows."""

    ai_service: AIAgentService

    async def execute(self, request: ChatRequest) -> ChatResponse:
        return await self.ai_service.chat(
            messages=request.messages,
            workflow_context=request.workflow_context,
        )
