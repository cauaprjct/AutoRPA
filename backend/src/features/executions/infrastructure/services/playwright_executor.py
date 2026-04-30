"""Playwright execution engine for running workflow steps."""
import asyncio
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from playwright.async_api import async_playwright, Page, Browser

from ...domain.entities.execution import ExecutionRun, ExecutionStep
from ...domain.repositories.execution_repository import ExecutionRepository
from .....presentation.websockets.execution_ws import notify_execution_update


class PlaywrightExecutor:
    """Executes workflow steps using Playwright browser automation."""

    def __init__(self, execution_repository: ExecutionRepository):
        self._repository = execution_repository
        self._browser: Optional[Browser] = None
        self._page: Optional[Page] = None

    async def execute(self, execution: ExecutionRun, workflow_data: dict) -> None:
        """Execute a workflow run."""
        execution.start()
        await self._repository.update(execution)
        await notify_execution_update(
            execution.id,
            status="running",
            message="Execution started",
        )

        try:
            async with async_playwright() as p:
                self._browser = await p.chromium.launch(headless=True)
                self._page = await self._browser.new_page()

                nodes = workflow_data.get("nodes", [])
                node_map = {n["id"]: n for n in nodes}

                for i, step in enumerate(execution.steps):
                    await self._execute_step(execution, step, node_map)
                    await notify_execution_update(
                        execution.id,
                        status=execution.status,
                        step_index=i,
                        step_status=step.status,
                        message=step.status,
                        screenshot_url=step.screenshot_url if step.status == "failed" else None,
                    )
                    if step.status == "failed":
                        execution.fail(step.error_message or "Step failed")
                        await self._repository.update(execution)
                        await notify_execution_update(
                            execution.id,
                            status="failed",
                            message=step.error_message or "Step failed",
                        )
                        return

                await self._browser.close()
                self._browser = None
                execution.complete({"message": "Workflow completed successfully"})
                await notify_execution_update(
                    execution.id,
                    status="completed",
                    message="Workflow completed successfully",
                )
        except Exception as e:
            execution.fail(str(e))
            await notify_execution_update(
                execution.id,
                status="failed",
                message=str(e),
            )
        finally:
            if self._browser:
                try:
                    await self._browser.close()
                except Exception:
                    pass
            await self._repository.update(execution)

    async def _execute_step(
        self,
        execution: ExecutionRun,
        step: ExecutionStep,
        node_map: dict,
    ) -> None:
        """Execute a single workflow step."""
        step.start()
        await self._repository.update(execution)

        try:
            node = node_map.get(step.node_id)
            if not node:
                raise ValueError(f"Node {step.node_id} not found")

            node_type = node.get("type", "")
            data = node.get("data", {})

            if node_type == "start":
                url = data.get("url", "https://example.com")
                await self._page.goto(url, wait_until="networkidle")
                step.complete({"url": url})

            elif node_type == "click":
                selector = data.get("selector", "")
                await self._page.click(selector)
                step.complete({"selector": selector, "action": "clicked"})

            elif node_type == "type":
                selector = data.get("selector", "")
                text = data.get("text", "")
                await self._page.fill(selector, text)
                step.complete({"selector": selector, "text": text})

            elif node_type == "extract":
                selector = data.get("selector", "")
                attribute = data.get("attribute", "textContent")
                element = await self._page.query_selector(selector)
                if element:
                    value = await element.get_attribute(attribute) or await element.text_content()
                    step.complete({"selector": selector, "value": value})
                else:
                    step.complete({"selector": selector, "value": None})

            elif node_type == "decision":
                condition = data.get("condition", "true")
                step.complete({"condition": condition, "result": True})

            elif node_type == "end":
                step.complete({"message": "Workflow ended"})

            else:
                step.complete({"message": f"Unknown node type: {node_type}"})

        except Exception as e:
            screenshot = None
            if self._page:
                try:
                    screenshot = f"screenshots/step_{step.id}.png"
                    await self._page.screenshot(path=screenshot)
                except Exception:
                    pass
            step.fail(str(e), screenshot)

        await self._repository.update(execution)
