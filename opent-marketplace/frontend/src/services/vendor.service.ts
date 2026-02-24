import { apiClient } from './api';
import type {
  Vendor,
  Product,
  PaginatedResponse,
  SearchFilters,
  Review,
} from '@types/index';

export const vendorService = {
  /**
   * Get all vendors with optional filters
   */
  getVendors: (filters?: SearchFilters & { page?: number; per_page?: number }) =>
    apiClient.get<PaginatedResponse<Vendor>>('/vendors', { params: filters }),

  /**
   * Get vendor by slug
   */
  getVendorBySlug: (slug: string) =>
    apiClient.get<Vendor>(`/vendors/${slug}`),

  /**
   * Get vendor products
   */
  getVendorProducts: (
    vendorId: string,
    params?: { page?: number; per_page?: number; category?: string }
  ) =>
    apiClient.get<PaginatedResponse<Product>>(`/vendors/${vendorId}/products`, {
      params,
    }),

  /**
   * Get vendor reviews
   */
  getVendorReviews: (
    vendorId: string,
    params?: { page?: number; per_page?: number }
  ) =>
    apiClient.get<PaginatedResponse<Review>>(`/vendors/${vendorId}/reviews`, {
      params,
    }),

  /**
   * Register as a vendor
   */
  registerVendor: (data: Partial<Vendor>) =>
    apiClient.post<Vendor>('/vendors/register', data),

  /**
   * Update vendor profile
   */
  updateVendor: (vendorId: string, data: Partial<Vendor>) =>
    apiClient.put<Vendor>(`/vendors/${vendorId}`, data),

  /**
   * Get nearby vendors
   */
  getNearbyVendors: (params: {
    latitude: number;
    longitude: number;
    radius?: number;
    page?: number;
    per_page?: number;
  }) =>
    apiClient.get<PaginatedResponse<Vendor>>('/vendors/nearby', { params }),
};
