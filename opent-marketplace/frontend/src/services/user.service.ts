import { apiClient } from './api';
import type { User, UserAddress, PaginatedResponse, Order } from '@types/index';

export const userService = {
  /**
   * Get current user profile
   */
  getProfile: () => apiClient.get<User>('/users/profile'),

  /**
   * Update user profile
   */
  updateProfile: (data: Partial<User>) =>
    apiClient.put<User>('/users/profile', data),

  /**
   * Upload avatar
   */
  uploadAvatar: (file: File) => {
    const formData = new FormData();
    formData.append('avatar', file);
    return apiClient.post<User>('/users/profile/avatar', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    });
  },

  /**
   * Get user addresses
   */
  getAddresses: () => apiClient.get<UserAddress[]>('/users/addresses'),

  /**
   * Add new address
   */
  addAddress: (data: Omit<UserAddress, 'id' | 'user_id'>) =>
    apiClient.post<UserAddress>('/users/addresses', data),

  /**
   * Update address
   */
  updateAddress: (addressId: string, data: Partial<UserAddress>) =>
    apiClient.put<UserAddress>(`/users/addresses/${addressId}`, data),

  /**
   * Delete address
   */
  deleteAddress: (addressId: string) =>
    apiClient.delete<void>(`/users/addresses/${addressId}`),

  /**
   * Set default address
   */
  setDefaultAddress: (addressId: string) =>
    apiClient.post<UserAddress>(`/users/addresses/${addressId}/default`),

  /**
   * Get user orders
   */
  getOrders: (params?: { page?: number; per_page?: number; status?: string }) =>
    apiClient.get<PaginatedResponse<Order>>('/users/orders', { params }),

  /**
   * Update notification preferences
   */
  updateNotificationPreferences: (preferences: User['notification_preferences']) =>
    apiClient.put<User>('/users/notification-preferences', { preferences }),
};
