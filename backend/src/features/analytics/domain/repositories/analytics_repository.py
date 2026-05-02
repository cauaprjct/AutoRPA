"""Analytics repository interface."""
from abc import ABC, abstractmethod
from datetime import date
from typing import Optional
from uuid import UUID

from ..entities import (
    ExecutionsByDayMetric,
    SuccessRateMetric,
    AverageDurationMetric,
    TopWorkflowMetric,
    FailuresByNodeTypeMetric,
)


class AnalyticsRepository(ABC):
    """Repository interface for analytics data."""

    @abstractmethod
    async def get_executions_by_day(
        self,
        tenant_id: UUID,
        start_date: date,
        end_date: date,
        workflow_id: Optional[UUID] = None,
    ) -> list[ExecutionsByDayMetric]:
        """Get executions grouped by day."""
        pass

    @abstractmethod
    async def get_success_rate(
        self,
        tenant_id: UUID,
        start_date: date,
        end_date: date,
        workflow_id: Optional[UUID] = None,
    ) -> SuccessRateMetric:
        """Get success rate metrics."""
        pass

    @abstractmethod
    async def get_average_duration(
        self,
        tenant_id: UUID,
        start_date: date,
        end_date: date,
        workflow_id: Optional[UUID] = None,
    ) -> list[AverageDurationMetric]:
        """Get average execution duration."""
        pass

    @abstractmethod
    async def get_top_workflows(
        self,
        tenant_id: UUID,
        start_date: date,
        end_date: date,
        limit: int = 10,
    ) -> list[TopWorkflowMetric]:
        """Get top executed workflows."""
        pass

    @abstractmethod
    async def get_failures_by_node_type(
        self,
        tenant_id: UUID,
        start_date: date,
        end_date: date,
        workflow_id: Optional[UUID] = None,
    ) -> list[FailuresByNodeTypeMetric]:
        """Get failures grouped by node type."""
        pass
