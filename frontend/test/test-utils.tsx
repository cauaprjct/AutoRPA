/**
 * Test Utilities for AutoRPA Studio Frontend
 * 
 * Provides custom render functions and utilities for testing React components
 * with all necessary providers (AuthContext, ThemeProvider, etc.)
 * 
 * Usage:
 * ```tsx
 * import { render, screen } from '@/test/test-utils';
 * 
 * // Render with default providers
 * render(<MyComponent />);
 * 
 * // Render with custom auth state
 * render(<MyComponent />, {
 *   authContext: {
 *     isAuthenticated: true,
 *     user: mockUser,
 *   }
 * });
 * ```
 */

import React, { ReactElement } from 'react';
import { render as rtlRender, RenderOptions } from '@testing-library/react';
import { ThemeProvider } from 'next-themes';
import { AuthContext } from '@/features/auth/context/AuthContext';
import { AuthContextType, UserRole, User } from '@/features/auth/types/auth.types';
import { vi } from 'vitest';

/**
 * Default mock user for testing
 */
export const mockUser: User = {
  id: 'test-user-id',
  tenant_id: 'test-tenant-id',
  email: 'test@example.com',
  full_name: 'Test User',
  role: UserRole.DEVELOPER,
  is_active: true,
  created_at: '2024-01-01T00:00:00Z',
  last_login: null,
};

/**
 * Create a mock AuthContext value with default values
 * Can be overridden with custom values
 */
export const createMockAuthContext = (
  overrides?: Partial<AuthContextType>
): AuthContextType => ({
  user: null,
  accessToken: null,
  refreshToken: null,
  isAuthenticated: false,
  isLoading: false,
  error: null,
  login: vi.fn(),
  register: vi.fn(),
  logout: vi.fn(),
  refreshAccessToken: vi.fn(),
  clearError: vi.fn(),
  ...overrides,
});

/**
 * Custom render options that extend RTL's RenderOptions
 */
interface CustomRenderOptions extends Omit<RenderOptions, 'wrapper'> {
  /**
   * Custom AuthContext value
   * If not provided, uses default unauthenticated state
   */
  authContext?: Partial<AuthContextType>;
  
  /**
   * Initial theme for ThemeProvider
   * Defaults to 'light'
   */
  theme?: 'light' | 'dark' | 'system';
  
  /**
   * Whether to wrap with ThemeProvider
   * Defaults to true
   */
  withTheme?: boolean;
  
  /**
   * Whether to wrap with AuthProvider
   * Defaults to true
   */
  withAuth?: boolean;
}

/**
 * Custom render function that wraps components with necessary providers
 * 
 * @param ui - React component to render
 * @param options - Custom render options
 * @returns RTL render result
 * 
 * @example
 * ```tsx
 * // Render with authenticated user
 * render(<Dashboard />, {
 *   authContext: {
 *     isAuthenticated: true,
 *     user: mockUser,
 *   }
 * });
 * 
 * // Render with dark theme
 * render(<MyComponent />, {
 *   theme: 'dark'
 * });
 * 
 * // Render without providers (for testing isolated components)
 * render(<Button />, {
 *   withAuth: false,
 *   withTheme: false,
 * });
 * ```
 */
export function render(
  ui: ReactElement,
  {
    authContext,
    theme = 'light',
    withTheme = true,
    withAuth = true,
    ...renderOptions
  }: CustomRenderOptions = {}
) {
  // Create mock auth context with provided overrides
  const mockAuthContext = createMockAuthContext(authContext);

  /**
   * Wrapper component that provides all necessary contexts
   */
  function Wrapper({ children }: { children: React.ReactNode }) {
    let wrappedChildren = children;

    // Wrap with AuthContext if enabled
    if (withAuth) {
      wrappedChildren = (
        <AuthContext.Provider value={mockAuthContext}>
          {wrappedChildren}
        </AuthContext.Provider>
      );
    }

    // Wrap with ThemeProvider if enabled
    if (withTheme) {
      wrappedChildren = (
        <ThemeProvider
          attribute="class"
          defaultTheme={theme}
          enableSystem={false}
          disableTransitionOnChange
        >
          {wrappedChildren}
        </ThemeProvider>
      );
    }

    return <>{wrappedChildren}</>;
  }

  return rtlRender(ui, { wrapper: Wrapper, ...renderOptions });
}

/**
 * Re-export everything from React Testing Library
 * This allows importing everything from a single location:
 * import { render, screen, fireEvent, waitFor } from '@/test/test-utils';
 */
export * from '@testing-library/react';

/**
 * Re-export userEvent for simulating user interactions
 */
export { default as userEvent } from '@testing-library/user-event';

/**
 * Helper function to create a mock authenticated user with specific role
 */
export const createMockUser = (overrides?: Partial<User>): User => ({
  ...mockUser,
  ...overrides,
});

/**
 * Helper function to create an admin user
 */
export const createAdminUser = (overrides?: Partial<User>): User =>
  createMockUser({ role: UserRole.ADMIN, ...overrides });

/**
 * Helper function to create a developer user
 */
export const createDeveloperUser = (overrides?: Partial<User>): User =>
  createMockUser({ role: UserRole.DEVELOPER, ...overrides });

/**
 * Helper function to create a viewer user
 */
export const createViewerUser = (overrides?: Partial<User>): User =>
  createMockUser({ role: UserRole.VIEWER, ...overrides });

/**
 * Helper to wait for loading states to complete
 * Useful for components that show loading spinners
 */
export const waitForLoadingToFinish = async () => {
  const { waitFor } = await import('@testing-library/react');
  await waitFor(() => {
    expect(document.querySelector('[data-loading="true"]')).not.toBeInTheDocument();
  });
};
