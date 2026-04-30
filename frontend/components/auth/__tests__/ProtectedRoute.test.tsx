/**
 * ProtectedRoute Component Tests
 * 
 * Tests for the ProtectedRoute component including:
 * - Loading state display
 * - Redirect for unauthenticated users
 * - Role-based access control
 * - Authorized access
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, createMockAuthContext } from '@/test/test-utils';
import { ProtectedRoute } from '../ProtectedRoute';
import { UserRole } from '@/features/auth/types/auth.types';

// Mock next/navigation
vi.mock('next/navigation', () => ({
  useRouter: () => ({
    push: vi.fn(),
    back: vi.fn(),
  }),
  usePathname: () => '/dashboard',
}));

// Mock framer-motion to avoid animation issues in tests
vi.mock('framer-motion', () => ({
  motion: {
    div: ({ children, ...props }: any) => <div {...props}>{children}</div>,
    button: ({ children, onClick, ...props }: any) => (
      <button onClick={onClick} {...props}>{children}</button>
    ),
  },
  AnimatePresence: ({ children }: any) => <>{children}</>,
}));

describe('ProtectedRoute', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it('should show loading skeleton when auth is loading', () => {
    render(
      <ProtectedRoute>
        <div>Protected Content</div>
      </ProtectedRoute>,
      {
        authContext: {
          isLoading: true,
        },
        withTheme: false,
      }
    );

    expect(screen.getByText('Authenticating...')).toBeInTheDocument();
    expect(screen.queryByText('Protected Content')).not.toBeInTheDocument();
  });

  it('should show loading when not authenticated', () => {
    render(
      <ProtectedRoute>
        <div>Protected Content</div>
      </ProtectedRoute>,
      {
        authContext: {
          isAuthenticated: false,
          isLoading: false,
        },
        withTheme: false,
      }
    );

    expect(screen.getByText('Authenticating...')).toBeInTheDocument();
    expect(screen.queryByText('Protected Content')).not.toBeInTheDocument();
  });

  it('should render children when authenticated', () => {
    render(
      <ProtectedRoute>
        <div>Protected Content</div>
      </ProtectedRoute>,
      {
        authContext: {
          isAuthenticated: true,
          isLoading: false,
          user: {
            id: '1',
            tenant_id: 'tenant-1',
            email: 'test@example.com',
            full_name: 'Test User',
            role: UserRole.DEVELOPER,
            is_active: true,
            created_at: '2024-01-01',
            last_login: null,
          },
        },
        withTheme: false,
      }
    );

    expect(screen.getByText('Protected Content')).toBeInTheDocument();
  });

  it('should show unauthorized when user lacks required role', () => {
    render(
      <ProtectedRoute requiredRoles={[UserRole.ADMIN]}>
        <div>Protected Content</div>
      </ProtectedRoute>,
      {
        authContext: {
          isAuthenticated: true,
          isLoading: false,
          user: {
            id: '1',
            tenant_id: 'tenant-1',
            email: 'test@example.com',
            full_name: 'Test User',
            role: UserRole.VIEWER,
            is_active: true,
            created_at: '2024-01-01',
            last_login: null,
          },
        },
        withTheme: false,
      }
    );

    expect(screen.getByText('Access Denied')).toBeInTheDocument();
    expect(screen.queryByText('Protected Content')).not.toBeInTheDocument();
  });

  it('should render children when user has one of the required roles', () => {
    render(
      <ProtectedRoute requiredRoles={[UserRole.ADMIN, UserRole.DEVELOPER]}>
        <div>Protected Content</div>
      </ProtectedRoute>,
      {
        authContext: {
          isAuthenticated: true,
          isLoading: false,
          user: {
            id: '1',
            tenant_id: 'tenant-1',
            email: 'test@example.com',
            full_name: 'Test User',
            role: UserRole.DEVELOPER,
            is_active: true,
            created_at: '2024-01-01',
            last_login: null,
          },
        },
        withTheme: false,
      }
    );

    expect(screen.getByText('Protected Content')).toBeInTheDocument();
  });

  it('should render children when no specific role is required', () => {
    render(
      <ProtectedRoute>
        <div>Protected Content</div>
      </ProtectedRoute>,
      {
        authContext: {
          isAuthenticated: true,
          isLoading: false,
          user: {
            id: '1',
            tenant_id: 'tenant-1',
            email: 'test@example.com',
            full_name: 'Test User',
            role: UserRole.VIEWER,
            is_active: true,
            created_at: '2024-01-01',
            last_login: null,
          },
        },
        withTheme: false,
      }
    );

    expect(screen.getByText('Protected Content')).toBeInTheDocument();
  });
});
