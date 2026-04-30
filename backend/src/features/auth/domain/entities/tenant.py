"""Tenant domain entity."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import UUID, uuid4


@dataclass
class Tenant:
    """
    Tenant entity representing an organization in the multi-tenant system.
    
    Each tenant has isolated data and resources.
    """
    
    id: UUID
    name: str
    slug: str
    is_active: bool
    created_at: datetime
    settings: dict[str, Any] = field(default_factory=dict)
    max_concurrent_executions: int = 10
    updated_at: datetime | None = None
    
    @staticmethod
    def create(
        name: str,
        slug: str,
        max_concurrent_executions: int = 10,
        settings: dict[str, Any] | None = None
    ) -> "Tenant":
        """
        Factory method to create a new tenant.
        
        Args:
            name: Tenant name
            slug: Unique slug for the tenant
            max_concurrent_executions: Maximum concurrent robot executions
            settings: Optional tenant-specific settings
            
        Returns:
            New Tenant instance
        """
        now = datetime.now(timezone.utc)
        return Tenant(
            id=uuid4(),
            name=name,
            slug=slug,
            is_active=True,
            created_at=now,
            updated_at=now,
            settings=settings or {},
            max_concurrent_executions=max_concurrent_executions
        )
    
    def update_settings(self, settings: dict[str, Any]) -> None:
        """Update tenant settings."""
        self.settings.update(settings)
        self.updated_at = datetime.now(timezone.utc)
    
    def deactivate(self) -> None:
        """Deactivate the tenant."""
        self.is_active = False
        self.updated_at = datetime.now(timezone.utc)
    
    def activate(self) -> None:
        """Activate the tenant."""
        self.is_active = True
        self.updated_at = datetime.now(timezone.utc)
    
    def can_execute_robot(self, current_executions: int) -> bool:
        """
        Check if tenant can execute another robot.
        
        Args:
            current_executions: Number of currently running executions
            
        Returns:
            True if tenant can execute another robot
        """
        return (
            self.is_active and 
            current_executions < self.max_concurrent_executions
        )
    
    def __str__(self) -> str:
        return f"Tenant({self.name}, slug={self.slug})"
