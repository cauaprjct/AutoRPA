"""Playwright execution engine for running workflow steps."""
import asyncio
import base64
import json
import re
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import UUID

from playwright.async_api import async_playwright, Page, Browser

from ...domain.entities.execution import ExecutionRun, ExecutionStep
from ...domain.repositories.execution_repository import ExecutionRepository
from .....presentation.websockets.execution_ws import notify_execution_update
from ....ai_agents.infrastructure.services.ai_agent_service import AIAgentService


class ExecutionContext:
    """Holds variables and extracted data during execution."""

    def __init__(self) -> None:
        self.variables: dict[str, Any] = {}

    def set(self, name: str, value: Any) -> None:
        self.variables[name] = value

    def get(self, name: str, default: Any = None) -> Any:
        return self.variables.get(name, default)

    def interpolate(self, text: str) -> str:
        """Replace {{var_name}} with variable values."""
        def replacer(match: re.Match) -> str:
            var_name = match.group(1).strip()
            return str(self.variables.get(var_name, match.group(0)))
        return re.sub(r"\{\{(\w+)\}\}", replacer, text)

    def interpolate_dict(self, data: dict) -> dict:
        """Interpolate all string values in a dict."""
        return {
            k: self.interpolate(v) if isinstance(v, str) else v
            for k, v in data.items()
        }


class PlaywrightExecutor:
    """Executes workflow steps using Playwright browser automation."""

    def __init__(self, execution_repository: ExecutionRepository, ai_service: Optional[AIAgentService] = None):
        self._repository = execution_repository
        self._browser: Optional[Browser] = None
        self._page: Optional[Page] = None
        self._context = ExecutionContext()
        self._ai_service = ai_service

    async def execute(self, execution: ExecutionRun, workflow_data: dict) -> None:
        """Execute a workflow run with graph traversal and branching."""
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
                await self._page.set_viewport_size({"width": 1920, "height": 1080})

                nodes = workflow_data.get("nodes", [])
                edges = workflow_data.get("edges", [])
                node_map = {n["id"]: n for n in nodes}

                # Build adjacency graph with edge labels for branching
                graph = self._build_graph(nodes, edges)

                # Find start node
                start_node = self._find_start_node(nodes)
                if not start_node:
                    execution.fail("No start node found in workflow")
                    await self._repository.update(execution)
                    return

                # Execute nodes following the graph
                current_node_id = start_node["id"]
                visited = set()
                step_index = 0

                while current_node_id and current_node_id not in visited:
                    visited.add(current_node_id)
                    node = node_map.get(current_node_id)
                    if not node:
                        break

                    # Find or create the step for this node
                    step = self._find_or_create_step(execution, node, step_index)
                    step_index += 1

                    # Execute the step
                    await self._execute_step(execution, step, node_map)

                    # Notify update
                    await notify_execution_update(
                        execution.id,
                        status=execution.status,
                        step_index=step.order_index,
                        step_status=step.status,
                        message=step.status,
                        screenshot_url=step.screenshot_url,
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

                    # Determine next node based on graph and decision result
                    current_node_id = self._get_next_node(
                        current_node_id, node, step, graph
                    )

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

    def _build_graph(self, nodes: list[dict], edges: list[dict]) -> dict[str, list[dict]]:
        """Build adjacency graph with edge metadata for branching."""
        graph: dict[str, list[dict]] = {n["id"]: [] for n in nodes}
        for edge in edges:
            source = edge.get("source")
            target = edge.get("target")
            label = edge.get("label", "") or ""
            source_handle = edge.get("sourceHandle", "") or ""
            if source and target and source in graph:
                graph[source].append({
                    "target": target,
                    "label": label.lower().strip(),
                    "source_handle": source_handle.lower().strip(),
                })
        return graph

    def _find_start_node(self, nodes: list[dict]) -> Optional[dict]:
        """Find the start node in the workflow."""
        for node in nodes:
            if node.get("type") == "start":
                return node
        return nodes[0] if nodes else None

    def _find_or_create_step(
        self, execution: ExecutionRun, node: dict, order_index: int
    ) -> ExecutionStep:
        """Find existing step or create a new one for graph traversal."""
        node_id = node.get("id", f"node_{order_index}")
        # Check if step already exists (from linear creation in router)
        for step in execution.steps:
            if step.node_id == node_id:
                return step
        # Create new step
        step = ExecutionStep.create(
            execution_id=execution.id,
            node_id=node_id,
            node_type=node.get("type", "unknown"),
            order_index=order_index,
            input_data=node.get("data", {}),
        )
        execution.add_step(step)
        return step

    def _get_next_node(
        self,
        current_id: str,
        current_node: dict,
        step: ExecutionStep,
        graph: dict[str, list[dict]],
    ) -> Optional[str]:
        """Determine the next node to execute based on graph edges and decision results."""
        neighbors = graph.get(current_id, [])
        if not neighbors:
            return None

        node_type = current_node.get("type", "")

        if node_type in ("decision", "ai_decision"):
            # Decision branching: use step result to choose path
            # ai_decision uses "ai_decision" key, regular decision uses "result"
            decision_result = step.output_data.get("ai_decision", step.output_data.get("result", True))

            # Try to find edges with matching labels/handles
            true_edge = None
            false_edge = None

            for edge in neighbors:
                label = edge.get("label", "")
                handle = edge.get("source_handle", "")

                # Check for true/yes/sim labels or handles
                if label in ("true", "yes", "sim", "verdadeiro") or "true" in handle:
                    true_edge = edge
                # Check for false/no/nao labels or handles
                elif label in ("false", "no", "não", "nao", "falso") or "false" in handle:
                    false_edge = edge

            if decision_result is True and true_edge:
                return true_edge["target"]
            elif decision_result is False and false_edge:
                return false_edge["target"]
            elif true_edge and false_edge:
                # Both edges exist but no clear match — use result
                return true_edge["target"] if decision_result else false_edge["target"]
            else:
                # Fallback: first neighbor for true, second for false
                if decision_result:
                    return neighbors[0]["target"] if neighbors else None
                else:
                    return neighbors[1]["target"] if len(neighbors) > 1 else None

        # Sequential: follow first edge
        return neighbors[0]["target"] if neighbors else None

    async def _execute_step(
        self,
        execution: ExecutionRun,
        step: ExecutionStep,
        node_map: dict,
    ) -> None:
        """Execute a single workflow step with variable interpolation and screenshots."""
        step.start()
        await self._repository.update(execution)

        try:
            node = node_map.get(step.node_id)
            if not node:
                raise ValueError(f"Node {step.node_id} not found")

            node_type = node.get("type", "")
            raw_data = node.get("data", {})

            # Interpolate variables in node data
            data = self._context.interpolate_dict(raw_data)

            if node_type == "start":
                url = data.get("url", "https://example.com")
                await self._page.goto(url, wait_until="networkidle")
                screenshot = await self._capture_screenshot()
                step.complete({"url": url}, screenshot_url=screenshot)

            elif node_type == "click":
                selector = data.get("selector", "")
                await self._page.click(selector)
                await self._page.wait_for_timeout(500)
                screenshot = await self._capture_screenshot()
                step.complete({"selector": selector, "action": "clicked"}, screenshot_url=screenshot)

            elif node_type == "type":
                selector = data.get("selector", "")
                text = data.get("text", "")
                submit = data.get("submit", False)
                await self._page.fill(selector, text)
                if submit:
                    await self._page.press(selector, "Enter")
                await self._page.wait_for_timeout(500)
                screenshot = await self._capture_screenshot()
                step.complete({"selector": selector, "text": text}, screenshot_url=screenshot)

            elif node_type == "extract":
                selector = data.get("selector", "")
                attribute = data.get("attribute", "textContent")
                var_name = data.get("variable_name", "")
                element = await self._page.query_selector(selector)
                if element:
                    if attribute == "textContent":
                        value = await element.text_content()
                    elif attribute == "innerHTML":
                        value = await element.inner_html()
                    else:
                        value = await element.get_attribute(attribute)
                    # Store extracted value in context
                    if var_name:
                        self._context.set(var_name, value)
                    elif value is not None:
                        # Auto-generate variable name from selector
                        auto_name = selector.replace("#", "").replace(".", "_").replace("[", "_").replace("]", "")[:30]
                        self._context.set(f"extract_{auto_name}", value)
                else:
                    value = None
                screenshot = await self._capture_screenshot()
                step.complete({"selector": selector, "attribute": attribute, "value": value}, screenshot_url=screenshot)

            elif node_type == "decision":
                condition_type = data.get("condition_type", "element_exists")
                result = await self._evaluate_condition(condition_type, data)
                screenshot = await self._capture_screenshot()
                step.complete(
                    {"condition_type": condition_type, "condition_data": data, "result": result},
                    screenshot_url=screenshot,
                )

            elif node_type == "ai_decision":
                prompt = data.get("prompt", "")
                analyze_screenshot = data.get("analyze_screenshot", True)
                result = await self._evaluate_ai_decision(prompt, analyze_screenshot)
                screenshot = await self._capture_screenshot()
                step.complete(
                    {"prompt": prompt, "ai_decision": result["decision"], "reasoning": result["reasoning"]},
                    screenshot_url=screenshot,
                )

            elif node_type == "end":
                screenshot = await self._capture_screenshot()
                step.complete({"message": "Workflow ended"}, screenshot_url=screenshot)

            else:
                step.complete({"message": f"Unknown node type: {node_type}"})

        except Exception as e:
            screenshot = None
            if self._page:
                try:
                    screenshot = await self._capture_screenshot()
                except Exception:
                    pass
            # Self-healing: try AI to fix broken selectors for click/type nodes
            if node_type in ("click", "type") and self._ai_service and self._ai_service.is_available:
                healed = await self._self_heal_selector(node_type, raw_data, str(e))
                if healed:
                    step.complete(healed, screenshot_url=screenshot)
                    await self._repository.update(execution)
                    return
            step.fail(str(e), screenshot)

        await self._repository.update(execution)

    async def _evaluate_condition(self, condition_type: str, data: dict) -> bool:
        """Evaluate a decision condition using Playwright."""
        if not self._page:
            return False

        if condition_type == "element_exists":
            selector = data.get("selector", data.get("condition", ""))
            if not selector:
                return False
            element = await self._page.query_selector(selector)
            return element is not None

        elif condition_type == "text_contains":
            selector = data.get("selector", "")
            text = data.get("text", data.get("value", ""))
            if not selector:
                return False
            element = await self._page.query_selector(selector)
            if element:
                content = await element.text_content()
                return text in (content or "")
            return False

        elif condition_type == "text_equals":
            selector = data.get("selector", "")
            text = data.get("text", data.get("value", ""))
            if not selector:
                return False
            element = await self._page.query_selector(selector)
            if element:
                content = await element.text_content()
                return (content or "").strip() == text.strip()
            return False

        elif condition_type == "element_visible":
            selector = data.get("selector", data.get("condition", ""))
            if not selector:
                return False
            element = await self._page.query_selector(selector)
            if element:
                return await element.is_visible()
            return False

        elif condition_type == "url_contains":
            url_text = data.get("text", data.get("value", ""))
            if url_text:
                return url_text in self._page.url
            return False

        elif condition_type == "custom":
            # Evaluate custom JavaScript expression
            expression = data.get("expression", data.get("condition", "true"))
            try:
                return await self._page.evaluate(f"() => {{ return Boolean({expression}); }}")
            except Exception:
                return False

        # Default: try as element_exists
        selector = data.get("condition", "")
        if selector:
            element = await self._page.query_selector(selector)
            return element is not None

        return True

    async def _evaluate_ai_decision(self, prompt: str, analyze_screenshot: bool = True) -> dict:
        """Evaluate a decision using AI (LLM) with optional screenshot analysis."""
        if not self._ai_service or not self._ai_service.is_available:
            return {"decision": True, "reasoning": "AI service unavailable, defaulting to True"}

        # Build context for AI
        context_parts = [f"Decision prompt: {prompt}"]

        if analyze_screenshot and self._page:
            screenshot = await self._capture_screenshot()
            if screenshot:
                context_parts.append(f"Current URL: {self._page.url}")

        # Get page text content for context (limited)
        if self._page:
            try:
                title = await self._page.title()
                context_parts.append(f"Page title: {title}")
            except Exception:
                pass

        # Ask AI to decide
        decision_prompt = (
            f"You are an RPA decision agent. Based on the context below, "
            f"decide if the condition is TRUE or FALSE.\n\n"
            f"{chr(10).join(context_parts)}\n\n"
            f"Respond ONLY with JSON: {{\"decision\": true/false, \"reasoning\": \"brief explanation\"}}"
        )

        try:
            from ....ai_agents.application.dtos.agent_dto import ChatMessage, ChatRequest
            request = ChatRequest(
                messages=[ChatMessage(role="user", content=decision_prompt)],
            )
            response = await self._ai_service.chat(
                messages=request.messages,
                workflow_context=None,
            )
            # Parse AI response
            text = response.message
            data = self._extract_json(text)
            decision = data.get("decision", True)
            reasoning = data.get("reasoning", text[:200])
            return {"decision": bool(decision), "reasoning": reasoning}
        except Exception as e:
            return {"decision": True, "reasoning": f"AI decision failed: {e}, defaulting to True"}

    async def _self_heal_selector(self, node_type: str, data: dict, error: str) -> Optional[dict]:
        """Try to fix a broken selector using AI analysis of the page HTML."""
        if not self._page or not self._ai_service:
            return None

        old_selector = data.get("selector", "")
        action_desc = "click" if node_type == "click" else "type into"

        try:
            # Get page HTML (limited to avoid token overflow)
            html = await self._page.content()
            html_snippet = html[:5000]  # First 5000 chars

            heal_prompt = (
                f"The CSS selector '{old_selector}' failed with error: {error}\n"
                f"I need to {action_desc} an element on the page.\n"
                f"Here is the page HTML:\n{html_snippet}\n\n"
                f"Suggest a new CSS selector that would work. "
                f"Respond ONLY with JSON: {{\"selector\": \"new.selector\", \"confidence\": 0.8}}"
            )

            from ....ai_agents.application.dtos.agent_dto import ChatMessage, ChatRequest
            request = ChatRequest(
                messages=[ChatMessage(role="user", content=heal_prompt)],
            )
            response = await self._ai_service.chat(
                messages=request.messages,
                workflow_context=None,
            )

            data = self._extract_json(response.message)
            new_selector = data.get("selector")

            if not new_selector or new_selector == old_selector:
                return None

            # Try the new selector
            element = await self._page.query_selector(new_selector)
            if not element:
                return None

            # Execute with healed selector
            if node_type == "click":
                await self._page.click(new_selector)
                await self._page.wait_for_timeout(500)
                return {
                    "selector": new_selector,
                    "original_selector": old_selector,
                    "action": "clicked (self-healed)",
                    "confidence": data.get("confidence", 0.5),
                }
            elif node_type == "type":
                text = self._context.interpolate(data.get("text", ""))
                await self._page.fill(new_selector, text)
                await self._page.wait_for_timeout(500)
                return {
                    "selector": new_selector,
                    "original_selector": old_selector,
                    "text": text,
                    "action": "typed (self-healed)",
                    "confidence": data.get("confidence", 0.5),
                }
        except Exception:
            return None

        return None

    @staticmethod
    def _extract_json(text: str) -> dict:
        """Extract JSON from text."""
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass
        match = re.search(r"\{[\s\S]*\}", text)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass
        return {}

    async def _capture_screenshot(self) -> Optional[str]:
        """Capture screenshot and return as base64 data URL."""
        if not self._page:
            return None
        try:
            screenshot_bytes = await self._page.screenshot(type="png")
            b64 = base64.b64encode(screenshot_bytes).decode("utf-8")
            return f"data:image/png;base64,{b64}"
        except Exception:
            return None
