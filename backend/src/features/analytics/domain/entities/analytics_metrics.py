"""Analytics metrics domain entities."""
from dataclasses import dataclass
from datetime import date
from typing import Optional
from uuid import UUID


@dataclass
class ExecutionsByDayMetric:
    """Executions count by day."""

    date: date
    total: int
    completed: int
    failed: int
    cancelled: int


@dataclass
class SuccessRateMetric:
    """Success rate metrics."""

    total_executions: int
    completed: int
    failed: int
    cancelled: int
    success_rate: float  # 0.0 to 100.0


@dataclass
class AverageDurationMetric:
    """Average execution duration metrics."""

    workflow_id: Optional[UUID]
    workflow_name: Optional[str]
    avg_duration_seconds: float
    min_duration_seconds: float
    max_duration_seconds: float
    total_executions: int


@dataclass
class TopWorkflowMetric:
    """Top executed workflows."""

    workflow_id: UUID
    workflow_name: str
    execution_count: int
    success_count: int
    failure_count: int
    success_rate: float


@dataclass
class FailuresByNodeTypeMetric:
    """Failures grouped by node type."""

    node_type: str
    failure_count: int
    total_steps: int
    failure_rate: float
