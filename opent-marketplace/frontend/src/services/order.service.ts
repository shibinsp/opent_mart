import { apiClient } from './api';
import type {
  Order,
  PaginatedResponse,
  PaymentIntent,
} from '@types/index';

export interface CreateOrderData {
  delivery_type: 'delivery' | 'pickup';
  payment_method: string;
  address_id?: string;
  special_instructions?: string;
  tip_amount?: number;
}

export const orderService = {
  /**
   * Create a new order
   */
  createOrder: (data: CreateOrderData) =>
    apiClient.post<Order>('/orders', data),

  /**
   * Get user's orders
   */
  getOrders: (params?: {
    page?: number;
    per_page?: number;
    status?: string;
  }) => apiClient.get<PaginatedResponse<Order>>('/orders', { params }),

  /**
   * Get order by ID
   */
  getOrderById: (orderId: string) =>
    apiClient.get<Order>(`/orders/${orderId}`),

  /**
   * Cancel an order
   */
  cancelOrder: (orderId: string, reason?: string) =>
    apiClient.post<Order>(`/orders/${orderId}/cancel`, { reason }),

  /**
   * Reorder a previous order
   */
  reorder: (orderId: string) =>
    apiClient.post<Order>(`/orders/${orderId}/reorder`),

  /**
   * Get order tracking information
   */
  getOrderTracking: (orderId: string) =>
    apiClient.get<Order>(`/orders/${orderId}/tracking`),

  /**
   * Create payment intent for order
   */
  createPaymentIntent: (orderId: string) =>
    apiClient.post<PaymentIntent>(`/orders/${orderId}/payment-intent`),

  /**
   * Confirm payment for order
   */
  confirmPayment: (orderId: string, paymentIntentId: string) =>
    apiClient.post<Order>(`/orders/${orderId}/confirm-payment`, {
      payment_intent_id: paymentIntentId,
    }),
};
