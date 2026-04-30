"""Unit tests for WorkflowValidator."""

from uuid import uuid4

import pytest

from src.features.workflows.domain.entities.workflow import Workflow
from src.features.workflows.domain.services.workflow_validator import (
    WorkflowValidator,
    WorkflowValidationError,
)


def _workflow_with(nodes, edges, name="Test"):
    """Helper to build a Workflow entity for validation tests."""
    return Workflow.create(
        tenant_id=uuid4(),
        name=name,
        nodes=nodes,
        edges=edges,
    )


class TestWorkflowValidatorValid:
    """Tests for valid workflow structures."""

    def test_empty_workflow_is_valid(self):
        """Empty workflow passes validation."""
        workflow = _workflow_with([], [])
        errors = WorkflowValidator().validate(workflow)
        assert errors == []

    def test_single_start_to_end(self):
        """Simple linear workflow is valid."""
        workflow = _workflow_with(
            nodes=[
                {"id": "s1", "type": "start"},
                {"id": "e1", "type": "end"},
            ],
            edges=[{"id": "e1", "source": "s1", "target": "e1"}],
        )
        errors = WorkflowValidator().validate(workflow)
        assert errors == []

    def test_linear_chain(self):
        """Linear chain of nodes is valid."""
        workflow = _workflow_with(
            nodes=[
                {"id": "s1", "type": "start"},
                {"id": "a1", "type": "click"},
                {"id": "e1", "type": "end"},
            ],
            edges=[
                {"id": "e1", "source": "s1", "target": "a1"},
                {"id": "e2", "source": "a1", "target": "e1"},
            ],
        )
        errors = WorkflowValidator().validate(workflow)
        assert errors == []


class TestWorkflowValidatorCycles:
    """Tests for cycle detection."""

    def test_cycle_detected(self):
        """Cycle in graph is detected."""
        workflow = _workflow_with(
            nodes=[
                {"id": "s1", "type": "start"},
                {"id": "a1", "type": "click"},
                {"id": "a2", "type": "click"},
            ],
            edges=[
                {"id": "e1", "source": "s1", "target": "a1"},
                {"id": "e2", "source": "a1", "target": "a2"},
                {"id": "e3", "source": "a2", "target": "a1"},
            ],
        )
        errors = WorkflowValidator().validate(workflow)
        assert any("Cycle detected" in e for e in errors)

    def test_self_loop_detected(self):
        """Self-loop on a node is detected as cycle."""
        workflow = _workflow_with(
            nodes=[
                {"id": "s1", "type": "start"},
                {"id": "a1", "type": "click"},
            ],
            edges=[
                {"id": "e1", "source": "s1", "target": "a1"},
                {"id": "e2", "source": "a1", "target": "a1"},
            ],
        )
        errors = WorkflowValidator().validate(workflow)
        assert any("Cycle detected" in e for e in errors)


class TestWorkflowValidatorStartEnd:
    """Tests for start/end node validation."""

    def test_multiple_start_nodes(self):
        """Multiple start nodes are flagged."""
        workflow = _workflow_with(
            nodes=[
                {"id": "s1", "type": "start"},
                {"id": "s2", "type": "start"},
                {"id": "e1", "type": "end"},
            ],
            edges=[
                {"id": "e1", "source": "s1", "target": "e1"},
            ],
        )
        errors = WorkflowValidator().validate(workflow)
        assert any("Multiple start nodes" in e for e in errors)

    def test_multiple_end_nodes(self):
        """Multiple end nodes are flagged."""
        workflow = _workflow_with(
            nodes=[
                {"id": "s1", "type": "start"},
                {"id": "e1", "type": "end"},
                {"id": "e2", "type": "end"},
            ],
            edges=[
                {"id": "e1", "source": "s1", "target": "e1"},
                {"id": "e2", "source": "s1", "target": "e2"},
            ],
        )
        errors = WorkflowValidator().validate(workflow)
        assert any("Multiple end nodes" in e for e in errors)

    def test_start_without_outgoing_edges(self):
        """Start node without outgoing edges is flagged."""
        workflow = _workflow_with(
            nodes=[
                {"id": "s1", "type": "start"},
                {"id": "e1", "type": "end"},
            ],
            edges=[
                {"id": "e1", "source": "e1", "target": "s1"},
            ],
        )
        errors = WorkflowValidator().validate(workflow)
        assert any("Start node 's1' has no outgoing edges" in e for e in errors)

    def test_end_without_incoming_edges(self):
        """End node without incoming edges is flagged."""
        workflow = _workflow_with(
            nodes=[
                {"id": "s1", "type": "start"},
                {"id": "e1", "type": "end"},
            ],
            edges=[
                {"id": "e1", "source": "s1", "target": "s1"},
            ],
        )
        errors = WorkflowValidator().validate(workflow)
        assert any("End node 'e1' has no incoming edges" in e for e in errors)


class TestWorkflowValidatorOrphanUnreachable:
    """Tests for orphan and unreachable nodes."""

    def test_orphan_node_no_connections(self):
        """Node with no incoming and no outgoing edges is flagged."""
        workflow = _workflow_with(
            nodes=[
                {"id": "s1", "type": "start"},
                {"id": "a1", "type": "click"},
                {"id": "e1", "type": "end"},
            ],
            edges=[
                {"id": "e1", "source": "s1", "target": "e1"},
            ],
        )
        errors = WorkflowValidator().validate(workflow)
        assert any("Orphan node 'a1'" in e for e in errors)

    def test_unreachable_node(self):
        """Node not reachable from start is flagged."""
        workflow = _workflow_with(
            nodes=[
                {"id": "s1", "type": "start"},
                {"id": "a1", "type": "click"},
                {"id": "e1", "type": "end"},
            ],
            edges=[
                {"id": "e1", "source": "s1", "target": "e1"},
                {"id": "e2", "source": "a1", "target": "e1"},
            ],
        )
        errors = WorkflowValidator().validate(workflow)
        assert any("unreachable" in e.lower() for e in errors)

    def test_start_node_not_flagged_as_unreachable(self):
        """Start node should not be flagged as unreachable even if isolated."""
        workflow = _workflow_with(
            nodes=[
                {"id": "s1", "type": "start"},
            ],
            edges=[],
        )
        errors = WorkflowValidator().validate(workflow)
        # Should only flag that start has no outgoing edges
        assert all("unreachable" not in e.lower() for e in errors)


class TestWorkflowValidatorRaiseOnError:
    """Tests for raise_on_error behavior."""

    def test_raise_on_error_raises_exception(self):
        """When raise_on_error=True, first error raises WorkflowValidationError."""
        workflow = _workflow_with(
            nodes=[
                {"id": "s1", "type": "start"},
                {"id": "s2", "type": "start"},
            ],
            edges=[],
        )
        with pytest.raises(WorkflowValidationError):
            WorkflowValidator().validate(workflow, raise_on_error=True)

    def test_raise_on_error_does_not_raise_when_valid(self):
        """When raise_on_error=True and valid, no exception."""
        workflow = _workflow_with(
            nodes=[
                {"id": "s1", "type": "start"},
                {"id": "e1", "type": "end"},
            ],
            edges=[{"id": "e1", "source": "s1", "target": "e1"}],
        )
        errors = WorkflowValidator().validate(workflow, raise_on_error=True)
        assert errors == []
