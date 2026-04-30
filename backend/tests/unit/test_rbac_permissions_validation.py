"""
Unit test for RBAC (Role-Based Access Control) permission validation.

This test validates the complete RBAC permission model without requiring database connectivity.
It tests the permission logic directly on User entities and UserRole value objects.

Task: 10.3 - Validate RBAC permissions
Requirements: 1.4, 1.5
"""

import pytest
from uuid import uuid4
from datetime import datetime, timezone

from src.features.auth.domain.entities.user import User
from src.features.auth.domain.value_objects.user_role import UserRole


class TestRBACPermissionModel:
    """
    Comprehensive validation of the RBAC permission model.
    
    This test validates that the permission model correctly implements:
    - Admin: Full access to all features
    - Developer: Can create/edit/execute but not manage users or delete
    - Viewer: Read-only access
    """
    
    def test_admin_role_has_all_permissions(self):
        """
        Test that Admin role has all permissions.
        
        Admin should have access to:
        - read, write, delete, execute
        - manage_users, manage_workflows, manage_executions, manage_documents
        - view_logs, manage_settings
        """
        tenant_id = uuid4()
        admin = User.create(
            tenant_id=tenant_id,
            email="admin@test.com",
            hashed_password="hashed_password",
            full_name="Admin User",
            role=UserRole.ADMIN,
        )
        
        # Core permissions
        assert admin.has_permission('read'), "Admin should have read permission"
        assert admin.has_permission('write'), "Admin should have write permission"
        assert admin.has_permission('delete'), "Admin should have delete permission"
        assert admin.has_permission('execute'), "Admin should have execute permission"
        
        # Management permissions
        assert admin.has_permission('manage_users'), "Admin should have manage_users permission"
        assert admin.has_permission('manage_workflows'), "Admin should have manage_workflows permission"
        assert admin.has_permission('manage_executions'), "Admin should have manage_executions permission"
        assert admin.has_permission('manage_documents'), "Admin should have manage_documents permission"
        assert admin.has_permission('manage_settings'), "Admin should have manage_settings permission"
        
        # Monitoring permissions
        assert admin.has_permission('view_logs'), "Admin should have view_logs permission"
        
        # Convenience methods
        assert admin.can_manage_users(), "Admin should be able to manage users"
        assert admin.can_execute_workflows(), "Admin should be able to execute workflows"
        assert admin.can_write(), "Admin should be able to write"
        assert admin.can_delete(), "Admin should be able to delete"
    
    def test_developer_role_has_limited_permissions(self):
        """
        Test that Developer role has limited permissions.
        
        Developer should have access to:
        - read, write, execute
        - manage_workflows, manage_executions, manage_documents
        - view_logs
        
        Developer should NOT have access to:
        - delete
        - manage_users
        - manage_settings
        """
        tenant_id = uuid4()
        developer = User.create(
            tenant_id=tenant_id,
            email="developer@test.com",
            hashed_password="hashed_password",
            full_name="Developer User",
            role=UserRole.DEVELOPER,
        )
        
        # Permissions developer SHOULD have
        assert developer.has_permission('read'), "Developer should have read permission"
        assert developer.has_permission('write'), "Developer should have write permission"
        assert developer.has_permission('execute'), "Developer should have execute permission"
        assert developer.has_permission('manage_workflows'), "Developer should have manage_workflows permission"
        assert developer.has_permission('manage_executions'), "Developer should have manage_executions permission"
        assert developer.has_permission('manage_documents'), "Developer should have manage_documents permission"
        assert developer.has_permission('view_logs'), "Developer should have view_logs permission"
        
        # Permissions developer should NOT have
        assert not developer.has_permission('delete'), "Developer should NOT have delete permission"
        assert not developer.has_permission('manage_users'), "Developer should NOT have manage_users permission"
        assert not developer.has_permission('manage_settings'), "Developer should NOT have manage_settings permission"
        
        # Convenience methods
        assert not developer.can_manage_users(), "Developer should NOT be able to manage users"
        assert developer.can_execute_workflows(), "Developer should be able to execute workflows"
        assert developer.can_write(), "Developer should be able to write"
        assert not developer.can_delete(), "Developer should NOT be able to delete"
    
    def test_viewer_role_has_read_only_permissions(self):
        """
        Test that Viewer role has read-only permissions.
        
        Viewer should have access to:
        - read
        - view_logs
        
        Viewer should NOT have access to:
        - write, delete, execute
        - manage_users, manage_workflows, manage_executions, manage_documents
        - manage_settings
        """
        tenant_id = uuid4()
        viewer = User.create(
            tenant_id=tenant_id,
            email="viewer@test.com",
            hashed_password="hashed_password",
            full_name="Viewer User",
            role=UserRole.VIEWER,
        )
        
        # Permissions viewer SHOULD have
        assert viewer.has_permission('read'), "Viewer should have read permission"
        assert viewer.has_permission('view_logs'), "Viewer should have view_logs permission"
        
        # Permissions viewer should NOT have
        assert not viewer.has_permission('write'), "Viewer should NOT have write permission"
        assert not viewer.has_permission('delete'), "Viewer should NOT have delete permission"
        assert not viewer.has_permission('execute'), "Viewer should NOT have execute permission"
        assert not viewer.has_permission('manage_users'), "Viewer should NOT have manage_users permission"
        assert not viewer.has_permission('manage_workflows'), "Viewer should NOT have manage_workflows permission"
        assert not viewer.has_permission('manage_executions'), "Viewer should NOT have manage_executions permission"
        assert not viewer.has_permission('manage_documents'), "Viewer should NOT have manage_documents permission"
        assert not viewer.has_permission('manage_settings'), "Viewer should NOT have manage_settings permission"
        
        # Convenience methods
        assert not viewer.can_manage_users(), "Viewer should NOT be able to manage users"
        assert not viewer.can_execute_workflows(), "Viewer should NOT be able to execute workflows"
        assert not viewer.can_write(), "Viewer should NOT be able to write"
        assert not viewer.can_delete(), "Viewer should NOT be able to delete"
    
    def test_inactive_user_has_no_permissions(self):
        """
        Test that inactive users have no permissions regardless of role.
        
        Even if a user has an admin role, if they are inactive, they should
        not have any permissions.
        """
        tenant_id = uuid4()
        inactive_admin = User.create(
            tenant_id=tenant_id,
            email="inactive@test.com",
            hashed_password="hashed_password",
            full_name="Inactive Admin",
            role=UserRole.ADMIN,
        )
        inactive_admin.deactivate()
        
        # Inactive user should have no permissions
        assert not inactive_admin.has_permission('read'), "Inactive user should NOT have read permission"
        assert not inactive_admin.has_permission('write'), "Inactive user should NOT have write permission"
        assert not inactive_admin.has_permission('delete'), "Inactive user should NOT have delete permission"
        assert not inactive_admin.has_permission('execute'), "Inactive user should NOT have execute permission"
        assert not inactive_admin.has_permission('manage_users'), "Inactive user should NOT have manage_users permission"
        
        # Convenience methods should also return False
        assert not inactive_admin.can_manage_users(), "Inactive user should NOT be able to manage users"
        assert not inactive_admin.can_execute_workflows(), "Inactive user should NOT be able to execute workflows"
        assert not inactive_admin.can_write(), "Inactive user should NOT be able to write"
        assert not inactive_admin.can_delete(), "Inactive user should NOT be able to delete"
    
    def test_complete_permission_matrix(self):
        """
        Test the complete RBAC permission matrix for all roles.
        
        This test validates the entire permission model in a single comprehensive test.
        
        Permission Matrix:
        | Permission         | Admin | Developer | Viewer |
        |--------------------|-------|-----------|--------|
        | read               | ✓     | ✓         | ✓      |
        | write              | ✓     | ✓         | ✗      |
        | delete             | ✓     | ✗         | ✗      |
        | execute            | ✓     | ✓         | ✗      |
        | manage_users       | ✓     | ✗         | ✗      |
        | manage_workflows   | ✓     | ✓         | ✗      |
        | manage_executions  | ✓     | ✓         | ✗      |
        | manage_documents   | ✓     | ✓         | ✗      |
        | view_logs          | ✓     | ✓         | ✓      |
        | manage_settings    | ✓     | ✗         | ✗      |
        """
        tenant_id = uuid4()
        
        # Create users with different roles
        admin = User.create(
            tenant_id=tenant_id,
            email="admin@matrix.com",
            hashed_password="hashed",
            full_name="Admin",
            role=UserRole.ADMIN,
        )
        
        developer = User.create(
            tenant_id=tenant_id,
            email="developer@matrix.com",
            hashed_password="hashed",
            full_name="Developer",
            role=UserRole.DEVELOPER,
        )
        
        viewer = User.create(
            tenant_id=tenant_id,
            email="viewer@matrix.com",
            hashed_password="hashed",
            full_name="Viewer",
            role=UserRole.VIEWER,
        )
        
        # Define the complete permission matrix
        permission_matrix = {
            'read': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: True,
                UserRole.VIEWER: True,
            },
            'write': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: True,
                UserRole.VIEWER: False,
            },
            'delete': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: False,
                UserRole.VIEWER: False,
            },
            'execute': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: True,
                UserRole.VIEWER: False,
            },
            'manage_users': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: False,
                UserRole.VIEWER: False,
            },
            'manage_workflows': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: True,
                UserRole.VIEWER: False,
            },
            'manage_executions': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: True,
                UserRole.VIEWER: False,
            },
            'manage_documents': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: True,
                UserRole.VIEWER: False,
            },
            'view_logs': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: True,
                UserRole.VIEWER: True,
            },
            'manage_settings': {
                UserRole.ADMIN: True,
                UserRole.DEVELOPER: False,
                UserRole.VIEWER: False,
            },
        }
        
        # Test all users against all permissions
        users = [
            (admin, "Admin"),
            (developer, "Developer"),
            (viewer, "Viewer"),
        ]
        
        failed_checks = []
        
        for user, role_name in users:
            for permission, expected_access in permission_matrix.items():
                has_access = user.has_permission(permission)
                expected = expected_access[user.role]
                
                if has_access != expected:
                    failed_checks.append(
                        f"{role_name} permission check failed for '{permission}': "
                        f"expected {expected}, got {has_access}"
                    )
        
        # Assert no failures
        assert not failed_checks, "\n".join(failed_checks)
        
        # Print success message with matrix
        print("\n✓ RBAC Permission Matrix Validation Complete")
        print("\nPermission Matrix:")
        print("| Permission         | Admin | Developer | Viewer |")
        print("|--------------------|-------|-----------|--------|")
        for permission in permission_matrix.keys():
            admin_check = "✓" if permission_matrix[permission][UserRole.ADMIN] else "✗"
            dev_check = "✓" if permission_matrix[permission][UserRole.DEVELOPER] else "✗"
            viewer_check = "✓" if permission_matrix[permission][UserRole.VIEWER] else "✗"
            print(f"| {permission:<18} | {admin_check:<5} | {dev_check:<9} | {viewer_check:<6} |")
    
    def test_user_role_permissions_property(self):
        """
        Test that UserRole enum correctly defines permissions for each role.
        
        This tests the permission sets at the UserRole level.
        """
        # Admin permissions
        admin_permissions = UserRole.ADMIN.permissions
        assert 'read' in admin_permissions
        assert 'write' in admin_permissions
        assert 'delete' in admin_permissions
        assert 'execute' in admin_permissions
        assert 'manage_users' in admin_permissions
        assert 'manage_workflows' in admin_permissions
        assert 'manage_executions' in admin_permissions
        assert 'manage_documents' in admin_permissions
        assert 'view_logs' in admin_permissions
        assert 'manage_settings' in admin_permissions
        
        # Developer permissions
        developer_permissions = UserRole.DEVELOPER.permissions
        assert 'read' in developer_permissions
        assert 'write' in developer_permissions
        assert 'execute' in developer_permissions
        assert 'manage_workflows' in developer_permissions
        assert 'manage_executions' in developer_permissions
        assert 'manage_documents' in developer_permissions
        assert 'view_logs' in developer_permissions
        assert 'delete' not in developer_permissions
        assert 'manage_users' not in developer_permissions
        assert 'manage_settings' not in developer_permissions
        
        # Viewer permissions
        viewer_permissions = UserRole.VIEWER.permissions
        assert 'read' in viewer_permissions
        assert 'view_logs' in viewer_permissions
        assert 'write' not in viewer_permissions
        assert 'delete' not in viewer_permissions
        assert 'execute' not in viewer_permissions
        assert 'manage_users' not in viewer_permissions
        assert 'manage_workflows' not in viewer_permissions
    
    def test_403_error_scenario_simulation(self):
        """
        Test scenarios that should result in 403 Forbidden errors.
        
        This simulates the behavior expected when users attempt unauthorized actions.
        Requirements: 1.5 - When user tries to access resource without permission,
        the system SHALL return error 403.
        """
        tenant_id = uuid4()
        
        # Scenario 1: Developer tries to delete (should be denied)
        developer = User.create(
            tenant_id=tenant_id,
            email="dev@test.com",
            hashed_password="hashed",
            full_name="Developer",
            role=UserRole.DEVELOPER,
        )
        assert not developer.has_permission('delete'), \
            "Developer attempting delete should be denied (403)"
        
        # Scenario 2: Developer tries to manage users (should be denied)
        assert not developer.has_permission('manage_users'), \
            "Developer attempting manage_users should be denied (403)"
        
        # Scenario 3: Viewer tries to write (should be denied)
        viewer = User.create(
            tenant_id=tenant_id,
            email="viewer@test.com",
            hashed_password="hashed",
            full_name="Viewer",
            role=UserRole.VIEWER,
        )
        assert not viewer.has_permission('write'), \
            "Viewer attempting write should be denied (403)"
        
        # Scenario 4: Viewer tries to execute (should be denied)
        assert not viewer.has_permission('execute'), \
            "Viewer attempting execute should be denied (403)"
        
        # Scenario 5: Viewer tries to manage workflows (should be denied)
        assert not viewer.has_permission('manage_workflows'), \
            "Viewer attempting manage_workflows should be denied (403)"
        
        print("\n✓ All 403 Forbidden scenarios validated correctly")


class TestRBACRequirementCompliance:
    """
    Test compliance with specific requirements from requirements.md.
    """
    
    def test_requirement_1_4_rbac_roles(self):
        """
        Requirement 1.4: THE Authentication_Service SHALL implement RBAC
        with roles: Admin, Developer, Viewer
        """
        # Verify all three roles exist
        assert UserRole.ADMIN.value == "admin"
        assert UserRole.DEVELOPER.value == "developer"
        assert UserRole.VIEWER.value == "viewer"
        
        # Verify each role has distinct permission sets
        admin_perms = UserRole.ADMIN.permissions
        dev_perms = UserRole.DEVELOPER.permissions
        viewer_perms = UserRole.VIEWER.permissions
        
        # Admin should have more permissions than Developer
        assert len(admin_perms) > len(dev_perms)
        
        # Developer should have more permissions than Viewer
        assert len(dev_perms) > len(viewer_perms)
        
        # Viewer should have the least permissions
        assert len(viewer_perms) == 2  # Only read and view_logs
        
        print("\n✓ Requirement 1.4 validated: RBAC with Admin, Developer, Viewer roles")
    
    def test_requirement_1_5_permission_denied_returns_403(self):
        """
        Requirement 1.5: WHEN a User tries to access resource without permission,
        THE Authentication_Service SHALL return error 403
        
        This test validates the permission check logic that would trigger 403 errors.
        """
        tenant_id = uuid4()
        
        # Create a viewer user
        viewer = User.create(
            tenant_id=tenant_id,
            email="viewer@test.com",
            hashed_password="hashed",
            full_name="Viewer",
            role=UserRole.VIEWER,
        )
        
        # Test that viewer lacks write permission (would trigger 403)
        assert not viewer.has_permission('write'), \
            "Viewer without write permission should trigger 403"
        
        # Test that viewer lacks execute permission (would trigger 403)
        assert not viewer.has_permission('execute'), \
            "Viewer without execute permission should trigger 403"
        
        # Test that viewer lacks manage_users permission (would trigger 403)
        assert not viewer.has_permission('manage_users'), \
            "Viewer without manage_users permission should trigger 403"
        
        print("\n✓ Requirement 1.5 validated: Permission checks for 403 errors")


if __name__ == "__main__":
    # Run tests with pytest
    pytest.main([__file__, "-v", "-s"])
