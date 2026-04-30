"""Unit tests for workflow use cases."""

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from src.features.workflows.application.dtos.workflow_dto import (
    CreateWorkflowDTO,
    UpdateWorkflowDTO,
    WorkflowEdge,
    WorkflowNode,
)
from src.features.workflows.application.use_cases.create_workflow import (
    CreateWorkflowUseCase,
)
from src.features.workflows.application.use_cases.delete_workflow import DeleteWorkflowUseCase
from src.features.workflows.application.use_cases.list_workflows import ListWorkflowsUseCase
from src.features.workflows.application.use_cases.update_workflow import (
    UpdateWorkflowUseCase,
    WorkflowNotFoundError,
)
from src.features.workflows.domain.entities.workflow import Workflow


def _sample_nodes():
    return [
        WorkflowNode(id="start-1", type="start", position={"x": 0, "y": 0}, data={}),
        WorkflowNode(id="end-1", type="end", position={"x": 200, "y": 0}, data={}),
    ]


def _sample_edges():
    return [
        WorkflowEdge(id="e1", source="start-1", target="end-1"),
    ]


@pytest.fixture
def mock_repository():
    """Provide a mock workflow repository."""
    repo = MagicMock()
    repo.create = AsyncMock()
    repo.get_by_id = AsyncMock()
    repo.list_by_tenant = AsyncMock()
    repo.update = AsyncMock()
    repo.delete = AsyncMock()
    return repo


class TestCreateWorkflowUseCase:
    """Tests for CreateWorkflowUseCase."""

    @pytest.mark.asyncio
    async def test_create_workflow_success(self, mock_repository):
        """Test successful workflow creation."""
        tenant_id = uuid4()
        user_id = uuid4()
        dto = CreateWorkflowDTO(
            name="New Workflow",
            description="A new workflow",
            nodes=_sample_nodes(),
            edges=_sample_edges(),
        )

        # Configure mock to return the workflow passed to it
        async def side_effect(workflow):
            return workflow

        mock_repository.create.side_effect = side_effect

        use_case = CreateWorkflowUseCase(workflow_repository=mock_repository)
        result = await use_case.execute(dto, tenant_id, user_id)

        assert result.name == "New Workflow"
        assert result.tenant_id == tenant_id
        assert result.created_by == user_id
        assert result.status == "draft"
        assert len(result.nodes) == 2
        assert len(result.edges) == 1
        mock_repository.create.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_create_workflow_with_empty_nodes_edges(self, mock_repository):
        """Test creation with empty nodes and edges."""
        tenant_id = uuid4()
        user_id = uuid4()
        dto = CreateWorkflowDTO(name="Empty Workflow")

        async def side_effect(workflow):
            return workflow

        mock_repository.create.side_effect = side_effect

        use_case = CreateWorkflowUseCase(workflow_repository=mock_repository)
        result = await use_case.execute(dto, tenant_id, user_id)

        assert result.name == "Empty Workflow"
        assert result.nodes == []
        assert result.edges == []


class TestListWorkflowsUseCase:
    """Tests for ListWorkflowsUseCase."""

    @pytest.mark.asyncio
    async def test_list_workflows_by_tenant(self, mock_repository):
        """Test listing workflows filters by tenant."""
        tenant_id = uuid4()
        workflow1 = Workflow.create(tenant_id=tenant_id, name="Workflow 1")
        workflow2 = Workflow.create(tenant_id=tenant_id, name="Workflow 2")

        mock_repository.list_by_tenant.return_value = [workflow1, workflow2]

        use_case = ListWorkflowsUseCase(workflow_repository=mock_repository)
        result = await use_case.execute(tenant_id)

        assert len(result) == 2
        assert result[0].name == "Workflow 1"
        assert result[1].name == "Workflow 2"
        mock_repository.list_by_tenant.assert_awaited_once_with(tenant_id)

    @pytest.mark.asyncio
    async def test_list_workflows_empty(self, mock_repository):
        """Test listing workflows returns empty list when none exist."""
        tenant_id = uuid4()
        mock_repository.list_by_tenant.return_value = []

        use_case = ListWorkflowsUseCase(workflow_repository=mock_repository)
        result = await use_case.execute(tenant_id)

        assert result == []


class TestUpdateWorkflowUseCase:
    """Tests for UpdateWorkflowUseCase."""

    @pytest.mark.asyncio
    async def test_update_workflow_success(self, mock_repository):
        """Test successful workflow update."""
        workflow_id = uuid4()
        tenant_id = uuid4()
        existing = Workflow.create(tenant_id=tenant_id, name="Old Name")
        existing.id = workflow_id

        mock_repository.get_by_id.return_value = existing

        async def side_effect(workflow):
            return workflow

        mock_repository.update.side_effect = side_effect

        dto = UpdateWorkflowDTO(name="New Name")
        use_case = UpdateWorkflowUseCase(workflow_repository=mock_repository)
        result = await use_case.execute(workflow_id, dto)

        assert result.name == "New Name"
        mock_repository.get_by_id.assert_awaited_once_with(workflow_id)
        mock_repository.update.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_update_workflow_not_found(self, mock_repository):
        """Test update raises error when workflow not found."""
        workflow_id = uuid4()
        mock_repository.get_by_id.return_value = None

        dto = UpdateWorkflowDTO(name="New Name")
        use_case = UpdateWorkflowUseCase(workflow_repository=mock_repository)

        with pytest.raises(WorkflowNotFoundError):
            await use_case.execute(workflow_id, dto)

    @pytest.mark.asyncio
    async def test_update_workflow_nodes_and_edges(self, mock_repository):
        """Test updating nodes and edges."""
        workflow_id = uuid4()
        tenant_id = uuid4()
        existing = Workflow.create(tenant_id=tenant_id, name="Test")
        existing.id = workflow_id

        mock_repository.get_by_id.return_value = existing

        async def side_effect(workflow):
            return workflow

        mock_repository.update.side_effect = side_effect

        dto = UpdateWorkflowDTO(
            nodes=_sample_nodes(),
            edges=_sample_edges(),
        )
        use_case = UpdateWorkflowUseCase(workflow_repository=mock_repository)
        result = await use_case.execute(workflow_id, dto)

        assert len(result.nodes) == 2
        assert len(result.edges) == 1


class TestDeleteWorkflowUseCase:
    """Tests for DeleteWorkflowUseCase."""

    @pytest.mark.asyncio
    async def test_delete_workflow_success(self, mock_repository):
        """Test successful workflow deletion."""
        workflow_id = uuid4()
        mock_repository.delete.return_value = True

        use_case = DeleteWorkflowUseCase(workflow_repository=mock_repository)
        result = await use_case.execute(workflow_id)

        assert result is True
        mock_repository.delete.assert_awaited_once_with(workflow_id)

    @pytest.mark.asyncio
    async def test_delete_workflow_not_found(self, mock_repository):
        """Test deletion returns False when workflow not found."""
        workflow_id = uuid4()
        mock_repository.delete.return_value = False

        use_case = DeleteWorkflowUseCase(workflow_repository=mock_repository)
        result = await use_case.execute(workflow_id)

        assert result is False
