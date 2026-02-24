import { apiClient } from './api';
import type {
  Product,
  Category,
  PaginatedResponse,
  SearchFilters,
  Review,
} from '@types/index';

export const productService = {
  /**
   * Get all products with optional filters
   */
  getProducts: (filters?: SearchFilters & { page?: number; per_page?: number }) =>
    apiClient.get<PaginatedResponse<Product>>('/products', { params: filters }),

  /**
   * Get product by slug
   */
  getProductBySlug: (slug: string) =>
    apiClient.get<Product>(`/products/${slug}`),

  /**
   * Get product categories
   */
  getCategories: () => apiClient.get<Category[]>('/products/categories'),

  /**
   * Get products by category
   */
  getProductsByCategory: (
    categorySlug: string,
    params?: { page?: number; per_page?: number }
  ) =>
    apiClient.get<PaginatedResponse<Product>>(
      `/products/category/${categorySlug}`,
      { params }
    ),

  /**
   * Search products
   */
  searchProducts: (
    query: string,
    params?: SearchFilters & { page?: number; per_page?: number }
  ) =>
    apiClient.get<PaginatedResponse<Product>>('/products/search', {
      params: { q: query, ...params },
    }),

  /**
   * Get product reviews
   */
  getProductReviews: (
    productId: string,
    params?: { page?: number; per_page?: number }
  ) =>
    apiClient.get<PaginatedResponse<Review>>(`/products/${productId}/reviews`, {
      params,
    }),

  /**
   * Add product review
   */
  addProductReview: (
    productId: string,
    data: {
      rating: number;
      title?: string;
      comment?: string;
      images?: string[];
    }
  ) => apiClient.post<Review>(`/products/${productId}/reviews`, data),

  /**
   * Get featured products
   */
  getFeaturedProducts: (params?: { limit?: number }) =>
    apiClient.get<Product[]>('/products/featured', { params }),

  /**
   * Get related products
   */
  getRelatedProducts: (productId: string, params?: { limit?: number }) =>
    apiClient.get<Product[]>(`/products/${productId}/related`, { params }),
};
