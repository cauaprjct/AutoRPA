"""Generate workflow use case."""
from dataclasses import dataclass

from ...infrastructure.services.ai_agent_service import AIAgentService
from ..dtos.agent_dto import GenerateWorkflowRequest, GenerateWorkflowResponse


@dataclass
class GenerateWorkflowUseCase:
    """Generate a workflow from natural language."""

    ai_service: AIAgentService

    async def execute(self, request: GenerateWorkflowRequest) -> GenerateWorkflowResponse:
        return await self.ai_service.generate_workflow(
            prompt=request.prompt,
            target_url=request.target_url,
        )
