"""ExecutionEngine - Motor de execução de workflows."""

import asyncio
from dataclasses import dataclass, field
from enum import Enum
from typing import Any
from uuid import UUID


class ExecutionStatus(str, Enum):
    """Status da execução."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class NodeStatus(str, Enum):
    """Status de um nó."""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


@dataclass
class ExecutionContext:
    """Contexto de execução com variáveis."""
    variables: dict[str, Any] = field(default_factory=dict)
    extracted_data: dict[str, Any] = field(default_factory=dict)
    screenshots: list[dict] = field(default_factory=list)
    logs: list[dict] = field(default_factory=list)

    def set_variable(self, name: str, value: Any) -> None:
        """Define uma variável."""
        self.variables[name] = value

    def get_variable(self, name: str, default: Any = None) -> Any:
        """Obtém uma variável."""
        return self.variables.get(name, default)

    def interpolate(self, text: str) -> str:
        """Interpola variáveis em texto: {{var_name}}."""
        result = text
        for name, value in self.variables.items():
            result = result.replace(f"{{{{{name}}}}}", str(value))
        return result


@dataclass
class NodeResult:
    """Resultado da execução de um nó."""
    node_id: str
    status: NodeStatus
    output: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    screenshot: str | None = None  # base64 ou URL
    execution_time_ms: int = 0


@dataclass
class ExecutionResult:
    """Resultado completo da execução."""
    execution_id: UUID
    workflow_id: UUID
    status: ExecutionStatus
    started_at: str
    completed_at: str | None = None
    node_results: list[NodeResult] = field(default_factory=list)
    context: ExecutionContext = field(default_factory=ExecutionContext)
    error_message: str | None = None


class ExecutionEngine:
    """Motor de execução de workflows."""

    def __init__(
        self,
        playwright_service: Any,  # PlaywrightService
        websocket_manager: Any | None = None,
        max_retries: int = 3,
        timeout_seconds: int = 30,
    ) -> None:
        self.playwright = playwright_service
        self.ws_manager = websocket_manager
        self.max_retries = max_retries
        self.timeout = timeout_seconds

    async def execute(
        self,
        execution_id: UUID,
        workflow_id: UUID,
        nodes: list[dict],
        edges: list[dict],
        tenant_id: UUID,
    ) -> ExecutionResult:
        """Executa um workflow completo."""
        from datetime import datetime, timezone

        started_at = datetime.now(timezone.utc).isoformat()
        context = ExecutionContext()
        node_results: list[NodeResult] = []

        # Build graph adjacency list
        graph = self._build_graph(nodes, edges)
        node_map = {n["id"]: n for n in nodes}

        # Find start node
        start_node = self._find_start_node(nodes)
        if not start_node:
            return ExecutionResult(
                execution_id=execution_id,
                workflow_id=workflow_id,
                status=ExecutionStatus.FAILED,
                started_at=started_at,
                error_message="No start node found in workflow",
            )

        # Execute starting from start node
        current_node_id = start_node["id"]
        visited = set()

        try:
            while current_node_id and current_node_id not in visited:
                visited.add(current_node_id)
                node = node_map.get(current_node_id)
                if not node:
                    break

                # Emit event: node_start
                await self._emit_event(
                    tenant_id,
                    execution_id,
                    {
                        "type": "node_start",
                        "node_id": current_node_id,
                        "node_type": node.get("type"),
                    },
                )

                # Execute node with retry logic
                result = await self._execute_node_with_retry(node, context)
                node_results.append(result)

                # Emit event: node_complete or error
                await self._emit_event(
                    tenant_id,
                    execution_id,
                    {
                        "type": "node_complete" if result.status == NodeStatus.COMPLETED else "node_error",
                        "node_id": current_node_id,
                        "status": result.status.value,
                        "error": result.error,
                    },
                )

                if result.status == NodeStatus.FAILED:
                    return ExecutionResult(
                        execution_id=execution_id,
                        workflow_id=workflow_id,
                        status=ExecutionStatus.FAILED,
                        started_at=started_at,
                        completed_at=datetime.now(timezone.utc).isoformat(),
                        node_results=node_results,
                        context=context,
                        error_message=result.error,
                    )

                # Determine next node
                current_node_id = self._get_next_node(
                    current_node_id, graph, node_map, result, context
                )

            # Success
            completed_at = datetime.now(timezone.utc).isoformat()
            return ExecutionResult(
                execution_id=execution_id,
                workflow_id=workflow_id,
                status=ExecutionStatus.COMPLETED,
                started_at=started_at,
                completed_at=completed_at,
                node_results=node_results,
                context=context,
            )

        except Exception as e:
            return ExecutionResult(
                execution_id=execution_id,
                workflow_id=workflow_id,
                status=ExecutionStatus.FAILED,
                started_at=started_at,
                completed_at=datetime.now(timezone.utc).isoformat(),
                node_results=node_results,
                context=context,
                error_message=str(e),
            )

    def _build_graph(self, nodes: list[dict], edges: list[dict]) -> dict[str, list[str]]:
        """Constrói grafo de adjacência."""
        graph: dict[str, list[str]] = {n["id"]: [] for n in nodes}
        for edge in edges:
            source = edge.get("source")
            target = edge.get("target")
            if source and target and source in graph:
                graph[source].append(target)
        return graph

    def _find_start_node(self, nodes: list[dict]) -> dict | None:
        """Encontra o nó de início."""
        for node in nodes:
            if node.get("type") == "start":
                return node
        # Fallback: primeiro nó
        return nodes[0] if nodes else None

    async def _execute_node_with_retry(
        self,
        node: dict,
        context: ExecutionContext,
    ) -> NodeResult:
        """Executa um nó com retry logic."""
        node_id = node["id"]
        node_type = node.get("type", "default")
        node_data = node.get("data", {})

        for attempt in range(self.max_retries):
            try:
                result = await asyncio.wait_for(
                    self._execute_node(node_type, node_data, context),
                    timeout=self.timeout,
                )
                result.node_id = node_id
                return result
            except asyncio.TimeoutError:
                if attempt == self.max_retries - 1:
                    return NodeResult(
                        node_id=node_id,
                        status=NodeStatus.FAILED,
                        error=f"Timeout after {self.timeout}s ({self.max_retries} attempts)",
                    )
                await asyncio.sleep(1 * (attempt + 1))  # Exponential backoff
            except Exception as e:
                if attempt == self.max_retries - 1:
                    return NodeResult(
                        node_id=node_id,
                        status=NodeStatus.FAILED,
                        error=str(e),
                    )
                await asyncio.sleep(1 * (attempt + 1))

        return NodeResult(
            node_id=node_id,
            status=NodeStatus.FAILED,
            error="Max retries exceeded",
        )

    async def _execute_node(
        self,
        node_type: str,
        node_data: dict,
        context: ExecutionContext,
    ) -> NodeResult:
        """Executa um nó específico."""
        import time

        start_time = time.time()

        # Interpolate variables in node data
        interpolated_data = {
            k: context.interpolate(v) if isinstance(v, str) else v
            for k, v in node_data.items()
        }

        output: dict[str, Any] = {}
        screenshot: str | None = None

        if node_type == "start":
            # Start node: navigate to URL
            url = interpolated_data.get("url", "about:blank")
            screenshot = await self.playwright.navigate(url)
            output["url"] = url

        elif node_type == "click":
            selector = interpolated_data.get("selector", "")
            if selector:
                screenshot = await self.playwright.click(selector)
            output["selector"] = selector

        elif node_type == "type":
            selector = interpolated_data.get("selector", "")
            text = interpolated_data.get("text", "")
            if selector:
                screenshot = await self.playwright.type(selector, text)
            output["selector"] = selector
            output["text"] = text

        elif node_type == "extract":
            selector = interpolated_data.get("selector", "")
            attribute = interpolated_data.get("attribute", "textContent")
            if selector:
                value, screenshot = await self.playwright.extract(selector, attribute)
                output["value"] = value
                output["selector"] = selector
                # Store in context for later use
                var_name = f"extract_{selector.replace('#', '').replace('.', '_')}"
                context.set_variable(var_name, value)

        elif node_type == "decision":
            condition = interpolated_data.get("condition", "")
            # Simple condition evaluation (element exists, etc.)
            result = await self.playwright.evaluate_condition(condition)
            output["condition"] = condition
            output["result"] = result

        elif node_type == "end":
            await self.playwright.close()
            output["message"] = "Execution completed"

        else:
            # Unknown node type - skip
            output["warning"] = f"Unknown node type: {node_type}"

        execution_time = int((time.time() - start_time) * 1000)

        return NodeResult(
            node_id="",  # filled by caller
            status=NodeStatus.COMPLETED,
            output=output,
            screenshot=screenshot,
            execution_time_ms=execution_time,
        )

    def _get_next_node(
        self,
        current_id: str,
        graph: dict[str, list[str]],
        node_map: dict[str, dict],
        result: NodeResult,
        context: ExecutionContext,
    ) -> str | None:
        """Determina o próximo nó a executar."""
        neighbors = graph.get(current_id, [])

        if not neighbors:
            return None

        current_node = node_map.get(current_id, {})

        # Decision node branching
        if current_node.get("type") == "decision":
            condition_result = result.output.get("result", True)
            # For now, simple true/false path (first neighbor = true, second = false)
            if len(neighbors) >= 2:
                return neighbors[0] if condition_result else neighbors[1]
            return neighbors[0] if neighbors else None

        # Sequential execution
        return neighbors[0] if neighbors else None

    async def _emit_event(
        self,
        tenant_id: UUID,
        execution_id: UUID,
        event: dict,
    ) -> None:
        """Emite evento via WebSocket se disponível."""
        if self.ws_manager:
            await self.ws_manager.broadcast(tenant_id, execution_id, event)
