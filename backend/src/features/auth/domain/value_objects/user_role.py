"""User role value object for RBAC."""
from enum import Enum


class UserRole(Enum):
    """User roles with hierarchical permissions."""
    
    ADMIN = "admin"
    DEVELOPER = "developer"
    VIEWER = "viewer"
    
    @property
    def permissions(self) -> set[str]:
        """Get permissions for this role."""
        permission_map = {
            UserRole.ADMIN: {
                'read', 'write', 'delete', 'execute', 'manage_users',
                'manage_workflows', 'manage_executions', 'manage_documents',
                'view_logs', 'manage_settings'
            },
            UserRole.DEVELOPER: {
                'read', 'write', 'execute',
                'manage_workflows', 'manage_executions', 'manage_documents',
                'view_logs'
            },
            UserRole.VIEWER: {
                'read', 'view_logs'
            }
        }
        return permission_map.get(self, set())
    
    def has_permission(self, action: str) -> bool:
        """Check if this role has permission for an action."""
        return action in self.permissions
    
    def __str__(self) -> str:
        return self.value
