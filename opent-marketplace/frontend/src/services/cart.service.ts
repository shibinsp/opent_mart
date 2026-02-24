import { apiClient } from './api';
import type { Cart, CartItem } from '@types/index';

export interface AddToCartData {
  product_id: string;
  variant_id?: string;
  quantity: number;
  special_instructions?: string;
}

export interface UpdateCartItemData {
  quantity: number;
  special_instructions?: string;
}

export const cartService = {
  /**
   * Get current cart
   */
  getCart: () => apiClient.get<Cart>('/cart'),

  /**
   * Add item to cart
   */
  addToCart: (data: AddToCartData) =>
    apiClient.post<Cart>('/cart/items', data),

  /**
   * Update cart item quantity
   */
  updateCartItem: (itemId: string, data: UpdateCartItemData) =>
    apiClient.put<CartItem>(`/cart/items/${itemId}`, data),

  /**
   * Remove item from cart
   */
  removeCartItem: (itemId: string) =>
    apiClient.delete<Cart>(`/cart/items/${itemId}`),

  /**
   * Clear cart
   */
  clearCart: () => apiClient.delete<Cart>('/cart'),

  /**
   * Apply promo code
   */
  applyPromoCode: (code: string) =>
    apiClient.post<Cart>('/cart/promo', { code }),

  /**
   * Remove promo code
   */
  removePromoCode: () => apiClient.delete<Cart>('/cart/promo'),

  /**
   * Sync cart with server (for guest users)
   */
  syncCart: (items: AddToCartData[]) =>
    apiClient.post<Cart>('/cart/sync', { items }),
};
