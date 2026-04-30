"""AI Agent service using Anthropic Claude."""
import json
import re
from typing import Optional
from uuid import uuid4

from anthropic import AsyncAnthropic

from ...application.dtos.agent_dto import (
    GenerateWorkflowResponse,
    GeneratedNode,
    GeneratedEdge,
    ChatMessage,
    ChatResponse,
)


SYSTEM_PROMPT_GENERATE = """You are an expert RPA workflow designer for AutoRPA Studio.
Generate a workflow as JSON given a natural language description.

Available node types:
- "start": entry point, data: {url: string}
- "click": clicks an element, data: {selector: string}
- "type": types text into input, data: {selector: string, text: string}
- "extract": extracts data, data: {selector: string, attribute: string}
- "decision": branches, data: {condition: string}
- "end": exit point, data: {}

Output ONLY valid JSON in this exact format (no markdown, no explanation outside JSON):
{
  "name": "...",
  "description": "...",
  "nodes": [
    {"id": "node_1", "type": "start", "position": {"x": 100, "y": 100}, "data": {"url": "..."}},
    ...
  ],
  "edges": [
    {"id": "edge_1", "source": "node_1", "target": "node_2"},
    ...
  ],
  "explanation": "..."
}

Always start with a "start" node and end with an "end" node. Use sequential IDs.
Position nodes in a vertical flow (x=100, y increments by 120)."""


SYSTEM_PROMPT_CHAT = """You are an AI assistant for AutoRPA Studio, an RPA platform.
Help users design, debug, and optimize their automation workflows.
Be concise and practical. Suggest specific node types and selectors when relevant."""


class AIAgentService:
    """Service for AI-powered workflow generation and chat."""

    def __init__(self, api_key: Optional[str] = None, model: str = "claude-3-5-sonnet-20241022"):
        if not api_key:
            self._client = None
        else:
            self._client = AsyncAnthropic(api_key=api_key)
        self._model = model

    @property
    def is_available(self) -> bool:
        return self._client is not None

    async def generate_workflow(self, prompt: str, target_url: Optional[str] = None) -> GenerateWorkflowResponse:
        """Generate a workflow from a natural language prompt."""
        if not self._client:
            return self._fallback_workflow(prompt, target_url)

        user_message = prompt
        if target_url:
            user_message += f"\n\nTarget URL: {target_url}"

        try:
            response = await self._client.messages.create(
                model=self._model,
                max_tokens=2048,
                system=SYSTEM_PROMPT_GENERATE,
                messages=[{"role": "user", "content": user_message}],
            )

            text = response.content[0].text if response.content else ""
            data = self._extract_json(text)

            return GenerateWorkflowResponse(
                name=data.get("name", "Generated Workflow"),
                description=data.get("description", prompt),
                nodes=[GeneratedNode(**n) for n in data.get("nodes", [])],
                edges=[GeneratedEdge(**e) for e in data.get("edges", [])],
                explanation=data.get("explanation", ""),
            )
        except Exception as e:
            fallback = self._fallback_workflow(prompt, target_url)
            fallback.explanation = f"AI generation failed ({e}); returned fallback template."
            return fallback

    async def chat(self, messages: list[ChatMessage], workflow_context: Optional[dict] = None) -> ChatResponse:
        """Chat with the AI about workflows."""
        if not self._client:
            return ChatResponse(
                message="AI service is not configured. Please set ANTHROPIC_API_KEY in settings.",
                suggestions=[],
            )

        system = SYSTEM_PROMPT_CHAT
        if workflow_context:
            system += f"\n\nCurrent workflow context:\n{json.dumps(workflow_context)[:2000]}"

        try:
            anthropic_messages = [{"role": m.role, "content": m.content} for m in messages]
            response = await self._client.messages.create(
                model=self._model,
                max_tokens=1024,
                system=system,
                messages=anthropic_messages,
            )
            text = response.content[0].text if response.content else ""
            return ChatResponse(message=text, suggestions=[])
        except Exception as e:
            return ChatResponse(message=f"Error: {e}", suggestions=[])

    def _extract_json(self, text: str) -> dict:
        """Extract JSON from response text."""
        # Try direct parse
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass
        # Try to find JSON block
        match = re.search(r"\{[\s\S]*\}", text)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass
        return {}

    def _fallback_workflow(self, prompt: str, target_url: Optional[str]) -> GenerateWorkflowResponse:
        """Fallback template when AI is not available."""
        url = target_url or "https://example.com"
        node_start = str(uuid4())
        node_end = str(uuid4())
        return GenerateWorkflowResponse(
            name="Generated Workflow",
            description=prompt[:200],
            nodes=[
                GeneratedNode(
                    id=node_start, type="start",
                    position={"x": 100, "y": 100},
                    data={"url": url, "label": "Start"},
                ),
                GeneratedNode(
                    id=node_end, type="end",
                    position={"x": 100, "y": 220},
                    data={"label": "End"},
                ),
            ],
            edges=[GeneratedEdge(id=str(uuid4()), source=node_start, target=node_end)],
            explanation="Template fallback (configure ANTHROPIC_API_KEY for AI generation).",
        )
