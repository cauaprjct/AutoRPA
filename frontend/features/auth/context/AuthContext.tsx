/**
 * Authentication Context Provider
 * 
 * Manages global authentication state including:
 * - User information
 * - JWT tokens (access and refresh)
 * - Authentication status
 * - Loading and error states
 * 
 * Provides methods for:
 * - login: Authenticate user
 * - register: Create new user
 * - logout: Clear authentication state
 * - refreshAccessToken: Manually refresh access token
 * 
 * Automatically refreshes tokens before expiration and persists
 * tokens in localStorage for session persistence.
 * 
 * Requirements: 1.1, 1.2, 1.3
 */

'use client';

import React, { createContext, useCallback, useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { tokenStorage } from '@/lib/api/client';
import * as authService from '../services/auth.service';
import {
  AuthContextType,
  AuthState,
  RegisterRequest,
  User,
} from '../types/auth.types';

/**
 * Initial authentication state
 */
const initialState: AuthState = {
  user: null,
  accessToken: null,
  refreshToken: null,
  isAuthenticated: false,
  isLoading: true,
  error: null,
};

/**
 * Authentication context
 */
export const AuthContext = createContext<AuthContextType | undefined>(undefined);

/**
 * Authentication Provider Props
 */
interface AuthProviderProps {
  children: React.ReactNode;
}

/**
 * Authentication Provider Component
 */
export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [state, setState] = useState<AuthState>(initialState);
  const router = useRouter();

  /**
   * Update state helper
   */
  const updateState = useCallback((updates: Partial<AuthState>) => {
    setState((prev) => ({ ...prev, ...updates }));
  }, []);

  /**
   * Clear error
   */
  const clearError = useCallback(() => {
    updateState({ error: null });
  }, [updateState]);

  /**
   * Login user
   */
  const login = useCallback(
    async (email: string, password: string, tenantId: string) => {
      try {
        updateState({ isLoading: true, error: null });

        const response = await authService.login(email, password, tenantId);

        // Store tokens
        tokenStorage.setTokens(response.access_token, response.refresh_token);

        // Update state
        updateState({
          user: response.user,
          accessToken: response.access_token,
          refreshToken: response.refresh_token,
          isAuthenticated: true,
          isLoading: false,
          error: null,
        });

        // Schedule token refresh
        scheduleTokenRefresh(response.expires_in);

        // Redirect to dashboard
        router.push('/dashboard');
      } catch (error) {
        const errorMessage =
          error instanceof Error ? error.message : 'Login failed';

        updateState({
          isLoading: false,
          error: errorMessage,
        });

        throw error;
      }
    },
    [updateState, router]
  );

  /**
   * Register new user
   */
  const register = useCallback(
    async (data: RegisterRequest) => {
      try {
        updateState({ isLoading: true, error: null });

        await authService.register(data);

        // After successful registration, automatically log in
        await login(data.email, data.password, data.tenant_id || "");
      } catch (error) {
        const errorMessage =
          error instanceof Error ? error.message : 'Registration failed';

        updateState({
          isLoading: false,
          error: errorMessage,
        });

        throw error;
      }
    },
    [updateState, login]
  );

  /**
   * Logout user
   */
  const logout = useCallback(() => {
    // Clear tokens from storage
    tokenStorage.clearTokens();

    // Reset state
    setState(initialState);

    // Redirect to login
    router.push('/login');
  }, [router]);

  /**
   * Refresh access token
   */
  const refreshAccessToken = useCallback(async () => {
    try {
      const currentRefreshToken = tokenStorage.getRefreshToken();

      if (!currentRefreshToken) {
        throw new Error('No refresh token available');
      }

      const response = await authService.refreshToken(currentRefreshToken);

      // Store new tokens
      tokenStorage.setTokens(response.access_token, response.refresh_token);

      // Update state
      updateState({
        accessToken: response.access_token,
        refreshToken: response.refresh_token,
      });

      // Schedule next refresh
      scheduleTokenRefresh(response.expires_in);
    } catch (error) {
      console.error('Token refresh failed:', error);
      logout();
    }
  }, [updateState, logout]);

  /**
   * Schedule automatic token refresh before expiration
   * Refreshes 1 minute before token expires
   */
  const scheduleTokenRefresh = useCallback(
    (expiresIn: number) => {
      // Convert expires_in (seconds) to milliseconds
      // Refresh 1 minute (60 seconds) before expiration
      const refreshTime = (expiresIn - 60) * 1000;

      if (refreshTime > 0) {
        setTimeout(() => {
          refreshAccessToken();
        }, refreshTime);
      }
    },
    [refreshAccessToken]
  );

  /**
   * Initialize authentication state on mount
   * Checks for existing tokens and validates them
   */
  useEffect(() => {
    const initializeAuth = async () => {
      try {
        const accessToken = tokenStorage.getAccessToken();
        const refreshToken = tokenStorage.getRefreshToken();

        if (!accessToken || !refreshToken) {
          updateState({ isLoading: false });
          return;
        }

        // Validate token by fetching current user
        const user = await authService.getCurrentUser();

        updateState({
          user,
          accessToken,
          refreshToken,
          isAuthenticated: true,
          isLoading: false,
        });

        // Schedule token refresh (assume 15 min = 900 seconds)
        scheduleTokenRefresh(900);
      } catch (error) {
        console.error('Auth initialization failed:', error);
        tokenStorage.clearTokens();
        updateState({ isLoading: false });
      }
    };

    initializeAuth();
  }, [updateState, scheduleTokenRefresh]);

  /**
   * Context value
   */
  const value: AuthContextType = {
    ...state,
    login,
    register,
    logout,
    refreshAccessToken,
    clearError,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};
