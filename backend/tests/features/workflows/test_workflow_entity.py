"""Unit tests for Workflow domain entity."""

from uuid import uuid4, UUID
from datetime import datetime, timezone

from src.features.workflows.domain.entities.workflow import Workflow


class TestWorkflowEntity:
    """Tests for Workflow domain entity."""

    def test_create_workflow_with_valid_data(self):
        """Test workflow creation with valid data."""
        tenant_id = uuid4()
        user_id = uuid4()

        workflow = Workflow.create(
            tenant_id=tenant_id,
            name="Test Workflow",
            description="A test workflow",
            created_by=user_id,
            nodes=[{"id": "1", "type": "start"}],
            edges=[{"id": "e1", "source": "1", "target": "2"}],
        )

        assert isinstance(workflow.id, UUID)
        assert workflow.tenant_id == tenant_id
        assert workflow.name == "Test Workflow"
        assert workflow.description == "A test workflow"
        assert workflow.created_by == user_id
        assert workflow.is_active is True
        assert workflow.status == "draft"
        assert len(workflow.nodes) == 1
        assert len(workflow.edges) == 1
        assert isinstance(workflow.created_at, datetime)
        assert isinstance(workflow.updated_at, datetime)

    def test_create_workflow_with_defaults(self):
        """Test workflow creation with minimal data."""
        tenant_id = uuid4()

        workflow = Workflow.create(tenant_id=tenant_id, name="Minimal Workflow")

        assert workflow.description is None
        assert workflow.created_by is None
        assert workflow.nodes == []
        assert workflow.edges == []
        assert workflow.is_active is True
        assert workflow.status == "draft"

    def test_update_workflow(self):
        """Test workflow update modifies fields and updated_at."""
        tenant_id = uuid4()
        workflow = Workflow.create(tenant_id=tenant_id, name="Original")
        original_updated_at = workflow.updated_at

        workflow.update(name="Updated", description="New desc")

        assert workflow.name == "Updated"
        assert workflow.description == "New desc"
        assert workflow.updated_at > original_updated_at

    def test_update_nodes_and_edges(self):
        """Test updating nodes and edges."""
        tenant_id = uuid4()
        workflow = Workflow.create(tenant_id=tenant_id, name="Test")

        new_nodes = [{"id": "a", "type": "click"}]
        new_edges = [{"id": "e", "source": "a", "target": "b"}]
        workflow.update(nodes=new_nodes, edges=new_edges)

        assert workflow.nodes == new_nodes
        assert workflow.edges == new_edges

    def test_update_status(self):
        """Test updating workflow status."""
        tenant_id = uuid4()
        workflow = Workflow.create(tenant_id=tenant_id, name="Test")

        workflow.update(status="active")

        assert workflow.status == "active"

    def test_activate_workflow(self):
        """Test workflow activation."""
        tenant_id = uuid4()
        workflow = Workflow.create(tenant_id=tenant_id, name="Test")
        workflow.deactivate()

        workflow.activate()

        assert workflow.is_active is True
        assert workflow.status == "active"

    def test_deactivate_workflow(self):
        """Test workflow deactivation."""
        tenant_id = uuid4()
        workflow = Workflow.create(tenant_id=tenant_id, name="Test")

        workflow.deactivate()

        assert workflow.is_active is False
        assert workflow.status == "draft"  # status unchanged

    def test_archive_workflow(self):
        """Test workflow archiving."""
        tenant_id = uuid4()
        workflow = Workflow.create(tenant_id=tenant_id, name="Test")

        workflow.archive()

        assert workflow.status == "archived"

    def test_belongs_to_tenant_true(self):
        """Test belongs_to_tenant returns True for matching tenant."""
        tenant_id = uuid4()
        workflow = Workflow.create(tenant_id=tenant_id, name="Test")

        assert workflow.belongs_to_tenant(tenant_id) is True

    def test_belongs_to_tenant_false(self):
        """Test belongs_to_tenant returns False for different tenant."""
        tenant_id = uuid4()
        other_tenant_id = uuid4()
        workflow = Workflow.create(tenant_id=tenant_id, name="Test")

        assert workflow.belongs_to_tenant(other_tenant_id) is False

    def test_workflow_str_representation(self):
        """Test __str__ output."""
        workflow = Workflow.create(tenant_id=uuid4(), name="My Workflow")

        assert str(workflow) == "Workflow(My Workflow, status=draft)"

    def test_workflow_repr(self):
        """Test __repr__ output."""
        tenant_id = uuid4()
        workflow = Workflow.create(tenant_id=tenant_id, name="My Workflow")

        repr_str = repr(workflow)
        assert "Workflow(" in repr_str
        assert "My Workflow" in repr_str
        assert "draft" in repr_str
        assert str(tenant_id) in repr_str

    def test_update_does_not_modify_none_fields(self):
        """Test that update with None values leaves fields unchanged."""
        tenant_id = uuid4()
        workflow = Workflow.create(
            tenant_id=tenant_id,
            name="Test",
            description="Original desc",
            nodes=[{"id": "1"}],
        )

        workflow.update(name=None, description=None, nodes=None)

        assert workflow.name == "Test"
        assert workflow.description == "Original desc"
        assert workflow.nodes == [{"id": "1"}]

    def test_timestamps_are_utc(self):
        """Test that created_at and updated_at are UTC."""
        tenant_id = uuid4()
        before = datetime.now(timezone.utc)
        workflow = Workflow.create(tenant_id=tenant_id, name="Test")
        after = datetime.now(timezone.utc)

        assert before <= workflow.created_at <= after
        assert workflow.created_at.tzinfo is timezone.utc
        assert workflow.updated_at.tzinfo is timezone.utc
