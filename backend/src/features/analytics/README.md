# 📊 Analytics Feature

Analytics module for AutoRPA Studio - provides comprehensive metrics and insights into workflow executions.

---

## 📁 Structure

```
analytics/
├── domain/
│   ├── entities/
│   │   └── analytics_metrics.py      # Domain entities for metrics
│   └── repositories/
│       └── analytics_repository.py   # Repository interface
├── infrastructure/
│   └── repositories/
│       └── analytics_repository_impl.py  # SQLAlchemy implementation
├── presentation/
│   ├── routers/
│   │   └── analytics_router.py       # FastAPI endpoints
│   └── schemas/
│       └── analytics_schemas.py      # Pydantic schemas
└── README.md
```

---

## 🎯 Features

### Metrics Available

1. **Executions by Day** - Daily execution counts with status breakdown
2. **Success Rate** - Overall success rate and status distribution
3. **Average Duration** - Execution duration statistics by workflow
4. **Top Workflows** - Most frequently executed workflows
5. **Failures by Node Type** - Failure analysis by node type
6. **Quick Stats** - Pre-calculated stats for common periods

---

## 🔌 API Endpoints

### Base URL
```
/analytics
```

### Authentication
All endpoints require authentication via JWT token:
```
Authorization: Bearer <access_token>
```

---

### 1. Executions by Day

**Endpoint:** `GET /analytics/executions-by-day`

**Description:** Returns daily execution counts grouped by status.

**Query Parameters:**
- `start_date` (required): Start date in YYYY-MM-DD format
- `end_date` (required): End date in YYYY-MM-DD format
- `workflow_id` (optional): Filter by specific workflow UUID

**Example Request:**
```bash
curl -X GET "http://localhost:8000/analytics/executions-by-day?start_date=2026-04-25&end_date=2026-05-02" \
  -H "Authorization: Bearer <token>"
```

**Example Response:**
```json
{
  "data": [
    {
      "date": "2026-04-25",
      "total": 15,
      "completed": 12,
      "failed": 2,
      "cancelled": 1
    },
    {
      "date": "2026-04-26",
      "total": 20,
      "completed": 18,
      "failed": 2,
      "cancelled": 0
    }
  ],
  "start_date": "2026-04-25",
  "end_date": "2026-05-02",
  "workflow_id": null
}
```

---

### 2. Success Rate

**Endpoint:** `GET /analytics/success-rate`

**Description:** Returns overall success rate and status breakdown.

**Query Parameters:**
- `start_date` (required): Start date in YYYY-MM-DD format
- `end_date` (required): End date in YYYY-MM-DD format
- `workflow_id` (optional): Filter by specific workflow UUID

**Example Request:**
```bash
curl -X GET "http://localhost:8000/analytics/success-rate?start_date=2026-04-25&end_date=2026-05-02" \
  -H "Authorization: Bearer <token>"
```

**Example Response:**
```json
{
  "total_executions": 100,
  "completed": 85,
  "failed": 12,
  "cancelled": 3,
  "success_rate": 85.0,
  "start_date": "2026-04-25",
  "end_date": "2026-05-02",
  "workflow_id": null
}
```

---

### 3. Average Duration

**Endpoint:** `GET /analytics/average-duration`

**Description:** Returns execution duration statistics by workflow.

**Query Parameters:**
- `start_date` (required): Start date in YYYY-MM-DD format
- `end_date` (required): End date in YYYY-MM-DD format
- `workflow_id` (optional): Filter by specific workflow UUID

**Example Request:**
```bash
curl -X GET "http://localhost:8000/analytics/average-duration?start_date=2026-04-25&end_date=2026-05-02" \
  -H "Authorization: Bearer <token>"
```

**Example Response:**
```json
{
  "data": [
    {
      "workflow_id": "123e4567-e89b-12d3-a456-426614174000",
      "workflow_name": "Login Automation",
      "avg_duration_seconds": 45.5,
      "min_duration_seconds": 30.2,
      "max_duration_seconds": 65.8,
      "total_executions": 25
    }
  ],
  "start_date": "2026-04-25",
  "end_date": "2026-05-02",
  "workflow_id": null
}
```

---

### 4. Top Workflows

**Endpoint:** `GET /analytics/top-workflows`

**Description:** Returns the most frequently executed workflows.

**Query Parameters:**
- `start_date` (required): Start date in YYYY-MM-DD format
- `end_date` (required): End date in YYYY-MM-DD format
- `limit` (optional): Number of workflows to return (default: 10, max: 50)

**Example Request:**
```bash
curl -X GET "http://localhost:8000/analytics/top-workflows?start_date=2026-04-25&end_date=2026-05-02&limit=5" \
  -H "Authorization: Bearer <token>"
```

**Example Response:**
```json
{
  "data": [
    {
      "workflow_id": "123e4567-e89b-12d3-a456-426614174000",
      "workflow_name": "Login Automation",
      "execution_count": 50,
      "success_count": 48,
      "failure_count": 2,
      "success_rate": 96.0
    }
  ],
  "start_date": "2026-04-25",
  "end_date": "2026-05-02",
  "limit": 5
}
```

---

### 5. Failures by Node Type

**Endpoint:** `GET /analytics/failures-by-node-type`

**Description:** Returns failure statistics grouped by node type.

**Query Parameters:**
- `start_date` (required): Start date in YYYY-MM-DD format
- `end_date` (required): End date in YYYY-MM-DD format
- `workflow_id` (optional): Filter by specific workflow UUID

**Example Request:**
```bash
curl -X GET "http://localhost:8000/analytics/failures-by-node-type?start_date=2026-04-25&end_date=2026-05-02" \
  -H "Authorization: Bearer <token>"
```

**Example Response:**
```json
{
  "data": [
    {
      "node_type": "click",
      "failure_count": 15,
      "total_steps": 200,
      "failure_rate": 7.5
    },
    {
      "node_type": "fill",
      "failure_count": 8,
      "total_steps": 150,
      "failure_rate": 5.33
    }
  ],
  "start_date": "2026-04-25",
  "end_date": "2026-05-02",
  "workflow_id": null
}
```

---

### 6. Quick Stats

**Endpoint:** `GET /analytics/quick-stats`

**Description:** Returns pre-calculated stats for common time periods.

**Query Parameters:**
- `period` (optional): Time period - "7d", "30d", or "90d" (default: "7d")

**Example Request:**
```bash
curl -X GET "http://localhost:8000/analytics/quick-stats?period=7d" \
  -H "Authorization: Bearer <token>"
```

**Example Response:**
```json
{
  "period": "7d",
  "start_date": "2026-04-25",
  "end_date": "2026-05-02",
  "success_rate": {
    "total_executions": 100,
    "completed": 85,
    "failed": 12,
    "success_rate": 85.0
  },
  "top_workflows": [
    {
      "workflow_id": "123e4567-e89b-12d3-a456-426614174000",
      "workflow_name": "Login Automation",
      "execution_count": 50,
      "success_rate": 96.0
    }
  ]
}
```

---

## 🔒 Security

### Authentication
All endpoints require a valid JWT access token obtained from `/auth/login`.

### Tenant Isolation
All queries are automatically filtered by the authenticated user's `tenant_id`. Users can only see analytics for their own tenant.

### Rate Limiting
Analytics endpoints are subject to the global rate limit (60 requests per minute).

---

## 🎨 Frontend Integration

### API Client
```typescript
import { getExecutionsByDay, getSuccessRate } from '@/lib/api/analytics';

// Get executions by day
const data = await getExecutionsByDay({
  start_date: '2026-04-25',
  end_date: '2026-05-02',
});

// Get success rate
const stats = await getSuccessRate({
  start_date: '2026-04-25',
  end_date: '2026-05-02',
});
```

### React Component
```tsx
import { useEffect, useState } from 'react';
import { getQuickStats } from '@/lib/api/analytics';

function AnalyticsDashboard() {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    getQuickStats('7d').then(setStats);
  }, []);

  return (
    <div>
      <h1>Analytics</h1>
      {stats && (
        <div>
          <p>Total: {stats.success_rate.total_executions}</p>
          <p>Success Rate: {stats.success_rate.success_rate}%</p>
        </div>
      )}
    </div>
  );
}
```

---

## 📊 Database Queries

### Executions by Day
```sql
SELECT 
  DATE(created_at) as date,
  COUNT(*) as total,
  SUM(CASE WHEN status = 'completed' THEN 1 ELSE 0 END) as completed,
  SUM(CASE WHEN status = 'failed' THEN 1 ELSE 0 END) as failed,
  SUM(CASE WHEN status = 'cancelled' THEN 1 ELSE 0 END) as cancelled
FROM execution_runs
WHERE tenant_id = ? 
  AND DATE(created_at) BETWEEN ? AND ?
GROUP BY DATE(created_at)
ORDER BY DATE(created_at);
```

### Average Duration
```sql
SELECT 
  workflow_id,
  workflows.name as workflow_name,
  AVG(EXTRACT(EPOCH FROM (completed_at - started_at))) as avg_duration,
  MIN(EXTRACT(EPOCH FROM (completed_at - started_at))) as min_duration,
  MAX(EXTRACT(EPOCH FROM (completed_at - started_at))) as max_duration,
  COUNT(*) as total
FROM execution_runs
JOIN workflows ON execution_runs.workflow_id = workflows.id
WHERE tenant_id = ?
  AND started_at IS NOT NULL
  AND completed_at IS NOT NULL
  AND DATE(created_at) BETWEEN ? AND ?
GROUP BY workflow_id, workflows.name
ORDER BY avg_duration DESC;
```

---

## 🧪 Testing

### Unit Tests
```python
# tests/features/analytics/test_analytics_repository.py
import pytest
from datetime import date
from src.features.analytics.infrastructure.repositories import AnalyticsRepositoryImpl

@pytest.mark.asyncio
async def test_get_success_rate(db_session, sample_executions):
    repo = AnalyticsRepositoryImpl(db_session)
    
    result = await repo.get_success_rate(
        tenant_id=sample_executions[0].tenant_id,
        start_date=date(2026, 4, 25),
        end_date=date(2026, 5, 2),
    )
    
    assert result.total_executions > 0
    assert result.success_rate >= 0
    assert result.success_rate <= 100
```

### Integration Tests
```python
# tests/features/analytics/test_analytics_api.py
import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_quick_stats_endpoint(client: AsyncClient, auth_headers):
    response = await client.get(
        "/analytics/quick-stats?period=7d",
        headers=auth_headers,
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "success_rate" in data
    assert "top_workflows" in data
```

---

## 🚀 Performance

### Query Optimization
- Indexes on `created_at`, `tenant_id`, `workflow_id`
- Aggregations use database-level functions
- Queries limited to specific date ranges
- Results cached when appropriate

### Expected Performance
- Executions by day: < 100ms
- Success rate: < 50ms
- Average duration: < 150ms
- Top workflows: < 100ms
- Failures by node type: < 200ms

---

## 📈 Future Enhancements

- [ ] Real-time metrics via WebSocket
- [ ] Materialized views for faster queries
- [ ] Redis caching for frequently accessed metrics
- [ ] Export to CSV/JSON
- [ ] Custom date ranges
- [ ] Comparison between periods
- [ ] Alerts and notifications
- [ ] Predictive analytics with ML

---

## 📝 Changelog

### v1.0.0 (2026-05-02)
- Initial implementation
- 6 analytics endpoints
- Clean Architecture structure
- Tenant isolation
- Recharts integration

---

**Last updated:** May 2, 2026
