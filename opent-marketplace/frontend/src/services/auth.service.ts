import { apiClient } from './api';
import type {
  AuthResponse,
  LoginCredentials,
  RegisterData,
  User,
  AuthTokens,
} from '@types/index';

export const authService = {
  /**
   * Login with phone and password
   */
  login: (credentials: LoginCredentials) =>
    apiClient.post<AuthResponse>('/auth/login', credentials),

  /**
   * Register a new user
   */
  register: (data: RegisterData) =>
    apiClient.post<AuthResponse>('/auth/register', data),

  /**
   * Request OTP for phone verification
   */
  requestOTP: (phone: string) =>
    apiClient.post<{ expires_in: number }>('/auth/otp/request', { phone }),

  /**
   * Verify OTP
   */
  verifyOTP: (phone: string, otp: string) =>
    apiClient.post<{ verified: boolean }>('/auth/otp/verify', { phone, otp }),

  /**
   * Get current user profile
   */
  getCurrentUser: () => apiClient.get<User>('/auth/me'),

  /**
   * Update user profile
   */
  updateProfile: (data: Partial<User>) =>
    apiClient.put<User>('/auth/profile', data),

  /**
   * Logout user
   */
  logout: () => apiClient.post('/auth/logout'),

  /**
   * Refresh access token
   */
  refreshToken: (refreshToken: string) =>
    apiClient.post<AuthTokens>('/auth/refresh', { refresh_token: refreshToken }),

  /**
   * Change password
   */
  changePassword: (data: {
    current_password: string;
    new_password: string;
  }) => apiClient.post('/auth/change-password', data),

  /**
   * Request password reset
   */
  forgotPassword: (phone: string) =>
    apiClient.post('/auth/forgot-password', { phone }),

  /**
   * Reset password with token
   */
  resetPassword: (data: {
    token: string;
    new_password: string;
  }) => apiClient.post('/auth/reset-password', data),
};
