"""Execution domain entity."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class ExecutionStep:
    """Execution step entity tracking individual node execution."""

    id: UUID
    execution_id: UUID
    node_id: str
    node_type: str
    status: str  # 'pending', 'running', 'completed', 'failed'
    input_data: dict
    output_data: dict
    error_message: Optional[str]
    screenshot_url: Optional[str]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    order_index: int
    created_at: datetime

    @staticmethod
    def create(
        execution_id: UUID,
        node_id: str,
        node_type: str,
        order_index: int,
        input_data: Optional[dict] = None,
    ) -> "ExecutionStep":
        now = datetime.now(timezone.utc)
        return ExecutionStep(
            id=uuid4(),
            execution_id=execution_id,
            node_id=node_id,
            node_type=node_type,
            status="pending",
            input_data=input_data or {},
            output_data={},
            error_message=None,
            screenshot_url=None,
            started_at=None,
            completed_at=None,
            order_index=order_index,
            created_at=now,
        )

    def start(self) -> None:
        """Mark step as started."""
        self.status = "running"
        self.started_at = datetime.now(timezone.utc)

    def complete(self, output_data: dict, screenshot_url: Optional[str] = None) -> None:
        """Mark step as completed."""
        self.status = "completed"
        self.output_data = output_data
        self.screenshot_url = screenshot_url
        self.completed_at = datetime.now(timezone.utc)

    def fail(self, error_message: str, screenshot_url: Optional[str] = None) -> None:
        """Mark step as failed."""
        self.status = "failed"
        self.error_message = error_message
        self.screenshot_url = screenshot_url
        self.completed_at = datetime.now(timezone.utc)


@dataclass
class ExecutionRun:
    """Execution run entity tracking a workflow execution."""

    id: UUID
    workflow_id: UUID
    tenant_id: UUID
    status: str  # 'pending', 'running', 'completed', 'failed', 'cancelled'
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    error_message: Optional[str]
    output_data: dict
    created_by: Optional[UUID]
    created_at: datetime
    updated_at: datetime
    steps: list[ExecutionStep] = field(default_factory=list)

    @staticmethod
    def create(
        workflow_id: UUID,
        tenant_id: UUID,
        created_by: Optional[UUID] = None,
    ) -> "ExecutionRun":
        now = datetime.now(timezone.utc)
        return ExecutionRun(
            id=uuid4(),
            workflow_id=workflow_id,
            tenant_id=tenant_id,
            status="pending",
            started_at=None,
            completed_at=None,
            error_message=None,
            output_data={},
            created_by=created_by,
            created_at=now,
            updated_at=now,
            steps=[],
        )

    def start(self) -> None:
        """Mark execution as started."""
        self.status = "running"
        self.started_at = datetime.now(timezone.utc)
        self.updated_at = datetime.now(timezone.utc)

    def complete(self, output_data: dict) -> None:
        """Mark execution as completed."""
        self.status = "completed"
        self.output_data = output_data
        self.completed_at = datetime.now(timezone.utc)
        self.updated_at = datetime.now(timezone.utc)

    def fail(self, error_message: str) -> None:
        """Mark execution as failed."""
        self.status = "failed"
        self.error_message = error_message
        self.completed_at = datetime.now(timezone.utc)
        self.updated_at = datetime.now(timezone.utc)

    def cancel(self) -> None:
        """Mark execution as cancelled."""
        self.status = "cancelled"
        self.completed_at = datetime.now(timezone.utc)
        self.updated_at = datetime.now(timezone.utc)

    def add_step(self, step: ExecutionStep) -> None:
        """Add a step to the execution."""
        self.steps.append(step)

    @property
    def is_finished(self) -> bool:
        """Check if execution has finished."""
        return self.status in ("completed", "failed", "cancelled")

    @property
    def progress(self) -> float:
        """Calculate execution progress (0.0 to 1.0)."""
        if not self.steps:
            return 0.0
        completed = sum(1 for s in self.steps if s.status in ("completed", "failed"))
        return completed / len(self.steps)
