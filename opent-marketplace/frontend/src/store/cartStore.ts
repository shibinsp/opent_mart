import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { CartItem } from '@types/index';

interface CartItemInput {
  productId: string;
  productName: string;
  productImage?: string;
  variantId?: string;
  variantName?: string;
  quantity: number;
  unitPrice: number;
  maxQuantity: number;
  specialInstructions?: string;
}

interface CartState {
  items: CartItemInput[];
  vendorId: string | null;
  vendorName: string | null;
  promoCode: string | null;
  discountAmount: number;
  addItem: (item: CartItemInput) => void;
  removeItem: (productId: string, variantId?: string) => void;
  updateQuantity: (productId: string, quantity: number, variantId?: string) => void;
  updateSpecialInstructions: (productId: string, instructions: string, variantId?: string) => void;
  clearCart: () => void;
  setPromoCode: (code: string | null, discountAmount?: number) => void;
  getItemCount: () => number;
  getSubtotal: () => number;
  getTotal: () => number;
  canAddVendor: (vendorId: string) => boolean;
}

export const useCartStore = create<CartState>()(
  persist(
    (set, get) => ({
      items: [],
      vendorId: null,
      vendorName: null,
      promoCode: null,
      discountAmount: 0,

      addItem: (item) => {
        const state = get();
        const existingItemIndex = state.items.findIndex(
          (i) =>
            i.productId === item.productId &&
            i.variantId === item.variantId
        );

        if (existingItemIndex >= 0) {
          // Update existing item
          const newItems = [...state.items];
          const existingItem = newItems[existingItemIndex];
          const newQuantity = Math.min(
            existingItem.quantity + item.quantity,
            item.maxQuantity
          );
          newItems[existingItemIndex] = { ...existingItem, quantity: newQuantity };
          set({ items: newItems });
        } else {
          // Add new item
          set({
            items: [...state.items, item],
            vendorId: item.productId.startsWith('vendor_') ? item.productId.split('_')[1] : state.vendorId,
          });
        }
      },

      removeItem: (productId, variantId) => {
        const state = get();
        const newItems = state.items.filter(
          (item) =>
            !(item.productId === productId && item.variantId === variantId)
        );
        
        set({
          items: newItems,
          vendorId: newItems.length === 0 ? null : state.vendorId,
          vendorName: newItems.length === 0 ? null : state.vendorName,
          promoCode: newItems.length === 0 ? null : state.promoCode,
          discountAmount: newItems.length === 0 ? 0 : state.discountAmount,
        });
      },

      updateQuantity: (productId, quantity, variantId) => {
        const state = get();
        const newItems = state.items.map((item) =>
          item.productId === productId && item.variantId === variantId
            ? { ...item, quantity: Math.min(quantity, item.maxQuantity) }
            : item
        );
        set({ items: newItems });
      },

      updateSpecialInstructions: (productId, instructions, variantId) => {
        const state = get();
        const newItems = state.items.map((item) =>
          item.productId === productId && item.variantId === variantId
            ? { ...item, specialInstructions: instructions }
            : item
        );
        set({ items: newItems });
      },

      clearCart: () =>
        set({
          items: [],
          vendorId: null,
          vendorName: null,
          promoCode: null,
          discountAmount: 0,
        }),

      setPromoCode: (code, discountAmount = 0) =>
        set({ promoCode: code, discountAmount }),

      getItemCount: () => {
        return get().items.reduce((sum, item) => sum + item.quantity, 0);
      },

      getSubtotal: () => {
        return get().items.reduce(
          (sum, item) => sum + item.unitPrice * item.quantity,
          0
        );
      },

      getTotal: () => {
        const state = get();
        const subtotal = state.items.reduce(
          (sum, item) => sum + item.unitPrice * item.quantity,
          0
        );
        return Math.max(0, subtotal - state.discountAmount);
      },

      canAddVendor: (vendorId) => {
        const state = get();
        return state.vendorId === null || state.vendorId === vendorId;
      },
    }),
    {
      name: 'cart-storage',
    }
  )
);
