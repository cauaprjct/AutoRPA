"""Analytics domain entities."""
from .analytics_metrics import (
    ExecutionsByDayMetric,
    SuccessRateMetric,
    AverageDurationMetric,
    TopWorkflowMetric,
    FailuresByNodeTypeMetric,
)

__all__ = [
    "ExecutionsByDayMetric",
    "SuccessRateMetric",
    "AverageDurationMetric",
    "TopWorkflowMetric",
    "FailuresByNodeTypeMetric",
]
