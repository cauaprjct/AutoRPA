'use client';

import { ErrorBoundary } from '@/components/common/error-boundary';
import type { ReactNode } from 'react';

interface DashboardErrorBoundaryProps {
  children: ReactNode;
}

export function DashboardErrorBoundary({ children }: DashboardErrorBoundaryProps) {
  return (
    <ErrorBoundary>
      {children}
    </ErrorBoundary>
  );
}
