"""WebSocket endpoint for real-time execution monitoring."""
import json
import logging
from typing import Dict, Set
from uuid import UUID

from fastapi import WebSocket, WebSocketDisconnect
from starlette.websockets import WebSocketState

logger = logging.getLogger(__name__)


class ExecutionConnectionManager:
    """Manages WebSocket connections per execution_id."""

    def __init__(self) -> None:
        # execution_id -> set of active websocket connections
        self._connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, execution_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        if execution_id not in self._connections:
            self._connections[execution_id] = set()
        self._connections[execution_id].add(websocket)
        logger.info(
            f"WebSocket connected for execution {execution_id} — total clients: {len(self._connections[execution_id])}"
        )

    def disconnect(self, execution_id: str, websocket: WebSocket) -> None:
        if execution_id in self._connections:
            self._connections[execution_id].discard(websocket)
            if not self._connections[execution_id]:
                del self._connections[execution_id]
        logger.info(f"WebSocket disconnected for execution {execution_id}")

    async def broadcast(self, execution_id: str, message: dict) -> None:
        """Broadcast a JSON message to all clients following a specific execution."""
        if execution_id not in self._connections:
            return
        payload = json.dumps(message)
        dead_sockets: list[WebSocket] = []
        for ws in list(self._connections[execution_id]):
            try:
                if ws.client_state == WebSocketState.CONNECTED:
                    await ws.send_text(payload)
            except Exception:
                dead_sockets.append(ws)
        for ws in dead_sockets:
            self.disconnect(execution_id, ws)


# Singleton manager (per-process; OK for single-instance deployments)
_manager = ExecutionConnectionManager()


async def websocket_execution_endpoint(websocket: WebSocket, execution_id: UUID) -> None:
    """FastAPI WebSocket endpoint handler."""
    exec_id_str = str(execution_id)
    await _manager.connect(exec_id_str, websocket)
    try:
        while True:
            # Keep connection alive; clients may send ping/heartbeat
            data = await websocket.receive_text()
            # Echo back heartbeat
            if data == "ping":
                await websocket.send_text("pong")
    except WebSocketDisconnect:
        _manager.disconnect(exec_id_str, websocket)
    except Exception:
        _manager.disconnect(exec_id_str, websocket)


async def notify_execution_update(
    execution_id: UUID,
    status: str,
    step_index: int | None = None,
    step_status: str | None = None,
    message: str | None = None,
    screenshot_url: str | None = None,
) -> None:
    """Send a real-time update to all connected WebSocket clients."""
    payload = {
        "type": "execution_update",
        "execution_id": str(execution_id),
        "status": status,
    }
    if step_index is not None:
        payload["step_index"] = step_index
    if step_status is not None:
        payload["step_status"] = step_status
    if message is not None:
        payload["message"] = message
    if screenshot_url is not None:
        payload["screenshot_url"] = screenshot_url

    await _manager.broadcast(str(execution_id), payload)
