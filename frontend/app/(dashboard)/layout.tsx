/**
 * Dashboard Layout
 * 
 * Layout for all dashboard pages.
 * Wraps all dashboard routes with ProtectedRoute for authentication.
 */

import { ProtectedRoute } from '@/components/auth';
import { AppLayout } from '@/components/layout';

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <ProtectedRoute>
      <AppLayout>{children}</AppLayout>
    </ProtectedRoute>
  );
}
