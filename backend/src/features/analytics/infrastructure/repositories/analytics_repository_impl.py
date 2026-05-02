"""SQLAlchemy analytics repository implementation."""
from datetime import date
from typing import Optional
from uuid import UUID

from sqlalchemy import select, func, case, cast, Integer, Float
from sqlalchemy.ext.asyncio import AsyncSession

from .....infrastructure.database.models import (
    ExecutionRun as ExecutionModel,
    ExecutionStep as StepModel,
    Workflow as WorkflowModel,
)
from ...domain.entities import (
    ExecutionsByDayMetric,
    SuccessRateMetric,
    AverageDurationMetric,
    TopWorkflowMetric,
    FailuresByNodeTypeMetric,
)
from ...domain.repositories import AnalyticsRepository


class AnalyticsRepositoryImpl(AnalyticsRepository):
    """SQLAlchemy implementation of AnalyticsRepository."""

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_executions_by_day(
        self,
        tenant_id: UUID,
        start_date: date,
        end_date: date,
        workflow_id: Optional[UUID] = None,
    ) -> list[ExecutionsByDayMetric]:
        """Get executions grouped by day."""
        query = (
            select(
                func.date(ExecutionModel.created_at).label("date"),
                func.count(ExecutionModel.id).label("total"),
                func.sum(
                    case((ExecutionModel.status == "completed", 1), else_=0)
                ).label("completed"),
                func.sum(
                    case((ExecutionModel.status == "failed", 1), else_=0)
                ).label("failed"),
                func.sum(
                    case((ExecutionModel.status == "cancelled", 1), else_=0)
                ).label("cancelled"),
            )
            .where(ExecutionModel.tenant_id == tenant_id)
            .where(func.date(ExecutionModel.created_at) >= start_date)
            .where(func.date(ExecutionModel.created_at) <= end_date)
            .group_by(func.date(ExecutionModel.created_at))
            .order_by(func.date(ExecutionModel.created_at))
        )

        if workflow_id:
            query = query.where(ExecutionModel.workflow_id == workflow_id)

        result = await self._session.execute(query)
        rows = result.all()

        return [
            ExecutionsByDayMetric(
                date=row.date,
                total=row.total,
                completed=row.completed or 0,
                failed=row.failed or 0,
                cancelled=row.cancelled or 0,
            )
            for row in rows
        ]

    async def get_success_rate(
        self,
        tenant_id: UUID,
        start_date: date,
        end_date: date,
        workflow_id: Optional[UUID] = None,
    ) -> SuccessRateMetric:
        """Get success rate metrics."""
        query = select(
            func.count(ExecutionModel.id).label("total"),
            func.sum(
                case((ExecutionModel.status == "completed", 1), else_=0)
            ).label("completed"),
            func.sum(
                case((ExecutionModel.status == "failed", 1), else_=0)
            ).label("failed"),
            func.sum(
                case((ExecutionModel.status == "cancelled", 1), else_=0)
            ).label("cancelled"),
        ).where(
            ExecutionModel.tenant_id == tenant_id,
            func.date(ExecutionModel.created_at) >= start_date,
            func.date(ExecutionModel.created_at) <= end_date,
        )

        if workflow_id:
            query = query.where(ExecutionModel.workflow_id == workflow_id)

        result = await self._session.execute(query)
        row = result.one()

        total = row.total or 0
        completed = row.completed or 0
        failed = row.failed or 0
        cancelled = row.cancelled or 0

        success_rate = (completed / total * 100) if total > 0 else 0.0

        return SuccessRateMetric(
            total_executions=total,
            completed=completed,
            failed=failed,
            cancelled=cancelled,
            success_rate=round(success_rate, 2),
        )

    async def get_average_duration(
        self,
        tenant_id: UUID,
        start_date: date,
        end_date: date,
        workflow_id: Optional[UUID] = None,
    ) -> list[AverageDurationMetric]:
        """Get average execution duration."""
        # Calculate duration in seconds using EXTRACT(EPOCH FROM ...)
        duration_expr = func.extract(
            "epoch",
            ExecutionModel.completed_at - ExecutionModel.started_at
        )

        query = (
            select(
                ExecutionModel.workflow_id,
                WorkflowModel.name.label("workflow_name"),
                func.avg(duration_expr).label("avg_duration"),
                func.min(duration_expr).label("min_duration"),
                func.max(duration_expr).label("max_duration"),
                func.count(ExecutionModel.id).label("total"),
            )
            .join(WorkflowModel, ExecutionModel.workflow_id == WorkflowModel.id)
            .where(
                ExecutionModel.tenant_id == tenant_id,
                ExecutionModel.started_at.isnot(None),
                ExecutionModel.completed_at.isnot(None),
                func.date(ExecutionModel.created_at) >= start_date,
                func.date(ExecutionModel.created_at) <= end_date,
            )
            .group_by(ExecutionModel.workflow_id, WorkflowModel.name)
            .order_by(func.avg(duration_expr).desc())
        )

        if workflow_id:
            query = query.where(ExecutionModel.workflow_id == workflow_id)

        result = await self._session.execute(query)
        rows = result.all()

        return [
            AverageDurationMetric(
                workflow_id=row.workflow_id,
                workflow_name=row.workflow_name,
                avg_duration_seconds=round(row.avg_duration or 0, 2),
                min_duration_seconds=round(row.min_duration or 0, 2),
                max_duration_seconds=round(row.max_duration or 0, 2),
                total_executions=row.total,
            )
            for row in rows
        ]

    async def get_top_workflows(
        self,
        tenant_id: UUID,
        start_date: date,
        end_date: date,
        limit: int = 10,
    ) -> list[TopWorkflowMetric]:
        """Get top executed workflows."""
        query = (
            select(
                ExecutionModel.workflow_id,
                WorkflowModel.name.label("workflow_name"),
                func.count(ExecutionModel.id).label("execution_count"),
                func.sum(
                    case((ExecutionModel.status == "completed", 1), else_=0)
                ).label("success_count"),
                func.sum(
                    case((ExecutionModel.status == "failed", 1), else_=0)
                ).label("failure_count"),
            )
            .join(WorkflowModel, ExecutionModel.workflow_id == WorkflowModel.id)
            .where(
                ExecutionModel.tenant_id == tenant_id,
                func.date(ExecutionModel.created_at) >= start_date,
                func.date(ExecutionModel.created_at) <= end_date,
            )
            .group_by(ExecutionModel.workflow_id, WorkflowModel.name)
            .order_by(func.count(ExecutionModel.id).desc())
            .limit(limit)
        )

        result = await self._session.execute(query)
        rows = result.all()

        return [
            TopWorkflowMetric(
                workflow_id=row.workflow_id,
                workflow_name=row.workflow_name,
                execution_count=row.execution_count,
                success_count=row.success_count or 0,
                failure_count=row.failure_count or 0,
                success_rate=round(
                    (row.success_count or 0) / row.execution_count * 100, 2
                )
                if row.execution_count > 0
                else 0.0,
            )
            for row in rows
        ]

    async def get_failures_by_node_type(
        self,
        tenant_id: UUID,
        start_date: date,
        end_date: date,
        workflow_id: Optional[UUID] = None,
    ) -> list[FailuresByNodeTypeMetric]:
        """Get failures grouped by node type."""
        query = (
            select(
                StepModel.node_type,
                func.sum(
                    case((StepModel.status == "failed", 1), else_=0)
                ).label("failure_count"),
                func.count(StepModel.id).label("total_steps"),
            )
            .join(ExecutionModel, StepModel.execution_id == ExecutionModel.id)
            .where(
                ExecutionModel.tenant_id == tenant_id,
                func.date(ExecutionModel.created_at) >= start_date,
                func.date(ExecutionModel.created_at) <= end_date,
            )
            .group_by(StepModel.node_type)
            .order_by(func.sum(case((StepModel.status == "failed", 1), else_=0)).desc())
        )

        if workflow_id:
            query = query.where(ExecutionModel.workflow_id == workflow_id)

        result = await self._session.execute(query)
        rows = result.all()

        return [
            FailuresByNodeTypeMetric(
                node_type=row.node_type,
                failure_count=row.failure_count or 0,
                total_steps=row.total_steps,
                failure_rate=round(
                    (row.failure_count or 0) / row.total_steps * 100, 2
                )
                if row.total_steps > 0
                else 0.0,
            )
            for row in rows
        ]
