/**
 * Authentication service
 * 
 * Provides methods for interacting with the authentication API:
 * - login: Authenticate user and receive JWT tokens
 * - register: Create new user account
 * - refreshToken: Refresh access token using refresh token
 * - getCurrentUser: Get current authenticated user information
 * 
 * Requirements: 1.1, 1.2, 1.3
 */

import apiClient, { handleAPIError } from '@/lib/api/client';
import {
  LoginRequest,
  LoginResponse,
  RegisterRequest,
  RefreshTokenRequest,
  TokenResponse,
  User,
} from '../types/auth.types';

/**
 * Login user with email and password
 */
export const login = async (
  email: string,
  password: string,
  tenantId: string
): Promise<LoginResponse> => {
  try {
    const payload: LoginRequest = {
      email,
      password,
      tenant_id: tenantId,
    };

    const response = await apiClient.post<LoginResponse>('/auth/login', payload);
    return response.data;
  } catch (error) {
    return handleAPIError(error);
  }
};

/**
 * Register new user
 */
export const register = async (data: RegisterRequest): Promise<User> => {
  try {
    const response = await apiClient.post<User>('/auth/register', data);
    return response.data;
  } catch (error) {
    return handleAPIError(error);
  }
};

/**
 * Refresh access token using refresh token
 */
export const refreshToken = async (refreshToken: string): Promise<TokenResponse> => {
  try {
    const payload: RefreshTokenRequest = {
      refresh_token: refreshToken,
    };

    const response = await apiClient.post<TokenResponse>('/auth/refresh', payload);
    return response.data;
  } catch (error) {
    return handleAPIError(error);
  }
};

/**
 * Get current authenticated user information
 */
export const getCurrentUser = async (): Promise<User> => {
  try {
    const response = await apiClient.get<User>('/auth/me');
    return response.data;
  } catch (error) {
    return handleAPIError(error);
  }
};

/**
 * Logout user (client-side only, clears tokens)
 */
export const logout = (): void => {
  // Token clearing is handled by AuthContext
  // This is a placeholder for future server-side logout if needed
};
