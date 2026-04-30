"""User domain entity."""
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID, uuid4

from ..value_objects.user_role import UserRole


@dataclass
class User:
    """
    User entity representing a user in the system.
    
    Each user belongs to a tenant and has a role that determines permissions.
    """
    
    id: UUID
    tenant_id: UUID
    email: str
    hashed_password: str
    full_name: str
    role: UserRole
    is_active: bool
    created_at: datetime
    last_login: Optional[datetime] = None
    
    @staticmethod
    def create(
        tenant_id: UUID,
        email: str,
        hashed_password: str,
        full_name: str,
        role: UserRole = UserRole.VIEWER
    ) -> "User":
        """
        Factory method to create a new user.
        
        Args:
            tenant_id: ID of the tenant this user belongs to
            email: User's email address
            hashed_password: Hashed password (never store plain text)
            full_name: User's full name
            role: User's role (default: VIEWER)
            
        Returns:
            New User instance
        """
        return User(
            id=uuid4(),
            tenant_id=tenant_id,
            email=email.lower().strip(),
            hashed_password=hashed_password,
            full_name=full_name,
            role=role,
            is_active=True,
            created_at=datetime.now(timezone.utc),
            last_login=None
        )
    
    def has_permission(self, action: str) -> bool:
        """
        Check if user has permission to perform an action.
        
        Implements RBAC (Role-Based Access Control) logic.
        
        Args:
            action: The action to check permission for
                   (e.g., 'read', 'write', 'execute', 'manage_users')
        
        Returns:
            True if user has permission, False otherwise
            
        Examples:
            >>> admin = User.create(tenant_id, "admin@example.com", "hash", "Admin", UserRole.ADMIN)
            >>> admin.has_permission('manage_users')
            True
            >>> viewer = User.create(tenant_id, "viewer@example.com", "hash", "Viewer", UserRole.VIEWER)
            >>> viewer.has_permission('write')
            False
        """
        if not self.is_active:
            return False
        
        return self.role.has_permission(action)
    
    def update_last_login(self) -> None:
        """Update the last login timestamp."""
        self.last_login = datetime.now(timezone.utc)
    
    def deactivate(self) -> None:
        """Deactivate the user account."""
        self.is_active = False
    
    def activate(self) -> None:
        """Activate the user account."""
        self.is_active = True
    
    def change_role(self, new_role: UserRole) -> None:
        """
        Change the user's role.
        
        Args:
            new_role: The new role to assign
        """
        self.role = new_role
    
    def belongs_to_tenant(self, tenant_id: UUID) -> bool:
        """
        Check if user belongs to a specific tenant.
        
        Args:
            tenant_id: Tenant ID to check
            
        Returns:
            True if user belongs to the tenant
        """
        return self.tenant_id == tenant_id
    
    def can_manage_users(self) -> bool:
        """Check if user can manage other users."""
        return self.has_permission('manage_users')
    
    def can_execute_workflows(self) -> bool:
        """Check if user can execute workflows."""
        return self.has_permission('execute')
    
    def can_write(self) -> bool:
        """Check if user can create/edit resources."""
        return self.has_permission('write')
    
    def can_delete(self) -> bool:
        """Check if user can delete resources."""
        return self.has_permission('delete')
    
    def __str__(self) -> str:
        return f"User({self.email}, role={self.role.value})"
    
    def __repr__(self) -> str:
        return (
            f"User(id={self.id}, email={self.email}, "
            f"role={self.role.value}, tenant_id={self.tenant_id})"
        )
