/**
 * Admin Page
 * 
 * Admin-only page demonstrating role-based access control.
 * Only users with ADMIN role can access this page.
 */

import { ProtectedRoute } from '@/components/auth';
import { UserRole } from '@/features/auth/types/auth.types';

export default function AdminPage() {
  return (
    <ProtectedRoute requiredRoles={[UserRole.ADMIN]}>
      <div className="container mx-auto p-8">
        <h1 className="text-4xl font-bold mb-4">Admin Panel</h1>
        <p className="text-muted-foreground mb-8">
          This page is only accessible to users with the ADMIN role.
        </p>

        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          <div className="glass-card p-6 rounded-lg">
            <h3 className="text-xl font-semibold mb-2">User Management</h3>
            <p className="text-sm text-muted-foreground">
              Manage users, roles, and permissions
            </p>
          </div>

          <div className="glass-card p-6 rounded-lg">
            <h3 className="text-xl font-semibold mb-2">Tenant Settings</h3>
            <p className="text-sm text-muted-foreground">
              Configure tenant-specific settings
            </p>
          </div>

          <div className="glass-card p-6 rounded-lg">
            <h3 className="text-xl font-semibold mb-2">System Logs</h3>
            <p className="text-sm text-muted-foreground">
              View and analyze system logs
            </p>
          </div>
        </div>
      </div>
    </ProtectedRoute>
  );
}
