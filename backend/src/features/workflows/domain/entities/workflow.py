"""Workflow domain entity."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4


@dataclass
class Workflow:
    """
    Workflow entity representing an automation workflow.

    Each workflow belongs to a tenant and contains nodes and edges
    that define the automation steps.
    """

    id: UUID
    tenant_id: UUID
    name: str
    description: Optional[str]
    is_active: bool
    status: str  # 'draft', 'active', 'archived'
    nodes: list
    edges: list
    created_by: Optional[UUID]
    created_at: datetime
    updated_at: datetime

    @staticmethod
    def create(
        tenant_id: UUID,
        name: str,
        description: Optional[str] = None,
        created_by: Optional[UUID] = None,
        nodes: Optional[list] = None,
        edges: Optional[list] = None,
    ) -> "Workflow":
        """
        Factory method to create a new workflow.

        Args:
            tenant_id: ID of the tenant this workflow belongs to
            name: Workflow name
            description: Optional workflow description
            created_by: ID of the user who created the workflow
            nodes: List of workflow nodes
            edges: List of workflow edges

        Returns:
            New Workflow instance
        """
        now = datetime.now(timezone.utc)
        return Workflow(
            id=uuid4(),
            tenant_id=tenant_id,
            name=name,
            description=description,
            is_active=True,
            status="draft",
            nodes=nodes or [],
            edges=edges or [],
            created_by=created_by,
            created_at=now,
            updated_at=now,
        )

    def update(
        self,
        name: Optional[str] = None,
        description: Optional[str] = None,
        nodes: Optional[list] = None,
        edges: Optional[list] = None,
        status: Optional[str] = None,
    ) -> None:
        """Update workflow properties."""
        if name is not None:
            self.name = name
        if description is not None:
            self.description = description
        if nodes is not None:
            self.nodes = nodes
        if edges is not None:
            self.edges = edges
        if status is not None:
            self.status = status
        self.updated_at = datetime.now(timezone.utc)

    def activate(self) -> None:
        """Activate the workflow."""
        self.is_active = True
        self.status = "active"
        self.updated_at = datetime.now(timezone.utc)

    def deactivate(self) -> None:
        """Deactivate the workflow."""
        self.is_active = False
        self.updated_at = datetime.now(timezone.utc)

    def archive(self) -> None:
        """Archive the workflow."""
        self.status = "archived"
        self.updated_at = datetime.now(timezone.utc)

    def belongs_to_tenant(self, tenant_id: UUID) -> bool:
        """Check if workflow belongs to a specific tenant."""
        return self.tenant_id == tenant_id

    def __str__(self) -> str:
        return f"Workflow({self.name}, status={self.status})"

    def __repr__(self) -> str:
        return (
            f"Workflow(id={self.id}, name={self.name}, "
            f"status={self.status}, tenant_id={self.tenant_id})"
        )
