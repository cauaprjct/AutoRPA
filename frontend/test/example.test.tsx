/**
 * Example Test File
 * 
 * This file demonstrates how to use the test utilities for writing tests.
 * You can delete this file once you're familiar with the testing setup.
 */

import { describe, it, expect, vi } from 'vitest';
import {
  render,
  screen,
  userEvent,
  createMockUser,
  createAdminUser,
  createDeveloperUser,
  createViewerUser,
} from '@/test/test-utils';
import { UserRole } from '@/features/auth/types/auth.types';

// Example component to test
function WelcomeMessage({ name }: { name: string }) {
  return <h1>Welcome, {name}!</h1>;
}

// Example component with authentication
function UserProfile() {
  return (
    <div>
      <h2>User Profile</h2>
      <p>This is a protected component</p>
    </div>
  );
}

// Example component with theme
function ThemedButton({ onClick }: { onClick: () => void }) {
  return (
    <button onClick={onClick} className="bg-primary text-primary-foreground">
      Click me
    </button>
  );
}

describe('Example Tests', () => {
  describe('Basic Component Test', () => {
    it('should render a simple component', () => {
      render(<WelcomeMessage name="John" />);
      expect(screen.getByText('Welcome, John!')).toBeInTheDocument();
    });
  });

  describe('Testing with Authentication', () => {
    it('should render with authenticated user', () => {
      const user = createMockUser({ full_name: 'Test User' });

      render(<UserProfile />, {
        authContext: {
          isAuthenticated: true,
          user,
        },
      });

      expect(screen.getByText('User Profile')).toBeInTheDocument();
    });

    it('should work with admin user', () => {
      const admin = createAdminUser();
      expect(admin.role).toBe(UserRole.ADMIN);
    });

    it('should work with developer user', () => {
      const developer = createDeveloperUser();
      expect(developer.role).toBe(UserRole.DEVELOPER);
    });

    it('should work with viewer user', () => {
      const viewer = createViewerUser();
      expect(viewer.role).toBe(UserRole.VIEWER);
    });
  });

  describe('Testing with Theme', () => {
    it('should render with light theme', () => {
      render(<ThemedButton onClick={() => {}} />, {
        theme: 'light',
      });

      expect(screen.getByRole('button')).toBeInTheDocument();
    });

    it('should render with dark theme', () => {
      render(<ThemedButton onClick={() => {}} />, {
        theme: 'dark',
      });

      expect(screen.getByRole('button')).toBeInTheDocument();
    });
  });

  describe('Testing User Interactions', () => {
    it('should handle button clicks', async () => {
      const user = userEvent.setup();
      const handleClick = vi.fn();

      render(<ThemedButton onClick={handleClick} />);

      const button = screen.getByRole('button');
      await user.click(button);

      expect(handleClick).toHaveBeenCalledTimes(1);
    });
  });

  describe('Testing without Providers', () => {
    it('should render without auth and theme providers', () => {
      render(<WelcomeMessage name="Jane" />, {
        withAuth: false,
        withTheme: false,
      });

      expect(screen.getByText('Welcome, Jane!')).toBeInTheDocument();
    });
  });
});
