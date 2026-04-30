/**
 * useAuth Hook
 * 
 * Custom React hook for accessing authentication context.
 * Provides convenient access to auth state and methods throughout the application.
 * 
 * Usage:
 * ```tsx
 * const { user, isAuthenticated, login, logout } = useAuth();
 * ```
 * 
 * Requirements: 1.1, 1.2, 1.3
 */

'use client';

import { useContext } from 'react';
import { AuthContext } from '../context/AuthContext';
import { AuthContextType, UserRole } from '../types/auth.types';

/**
 * Hook to access authentication context
 * 
 * @throws Error if used outside of AuthProvider
 * @returns AuthContextType with auth state and methods
 */
export const useAuth = (): AuthContextType => {
  const context = useContext(AuthContext);

  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }

  return context;
};

/**
 * Hook to check if user has specific role
 * 
 * @param requiredRole - Role to check against
 * @returns boolean indicating if user has the required role
 */
export const useHasRole = (requiredRole: UserRole): boolean => {
  const { user } = useAuth();
  return user?.role === requiredRole;
};

/**
 * Hook to check if user has any of the specified roles
 * 
 * @param roles - Array of roles to check against
 * @returns boolean indicating if user has any of the required roles
 */
export const useHasAnyRole = (roles: string[]): boolean => {
  const { user } = useAuth();
  return user ? roles.includes(user.role) : false;
};
