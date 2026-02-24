import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import toast from 'react-hot-toast';
import { cartService } from '@services/cart.service';
import { QUERY_KEYS } from '@utils/constants';
import type { Cart, CartItem } from '@types/index';

export function useCart() {
  const queryClient = useQueryClient();

  // Get cart query
  const { data: cart, isLoading } = useQuery({
    queryKey: [QUERY_KEYS.CART.DETAIL],
    queryFn: () => cartService.getCart(),
    staleTime: 1000 * 60, // 1 minute
  });

  // Add to cart mutation
  const addToCartMutation = useMutation({
    mutationFn: ({
      productId,
      quantity,
      variantId,
      specialInstructions,
    }: {
      productId: string;
      quantity: number;
      variantId?: string;
      specialInstructions?: string;
    }) =>
      cartService.addToCart({
        product_id: productId,
        quantity,
        variant_id: variantId,
        special_instructions: specialInstructions,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.CART.DETAIL] });
      toast.success('Added to cart');
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Failed to add to cart');
    },
  });

  // Update cart item mutation
  const updateCartItemMutation = useMutation({
    mutationFn: ({
      itemId,
      quantity,
      specialInstructions,
    }: {
      itemId: string;
      quantity: number;
      specialInstructions?: string;
    }) =>
      cartService.updateCartItem(itemId, {
        quantity,
        special_instructions: specialInstructions,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.CART.DETAIL] });
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Failed to update cart');
    },
  });

  // Remove from cart mutation
  const removeFromCartMutation = useMutation({
    mutationFn: (itemId: string) => cartService.removeCartItem(itemId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.CART.DETAIL] });
      toast.success('Removed from cart');
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Failed to remove from cart');
    },
  });

  // Clear cart mutation
  const clearCartMutation = useMutation({
    mutationFn: () => cartService.clearCart(),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.CART.DETAIL] });
      toast.success('Cart cleared');
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Failed to clear cart');
    },
  });

  // Apply promo code mutation
  const applyPromoCodeMutation = useMutation({
    mutationFn: (code: string) => cartService.applyPromoCode(code),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.CART.DETAIL] });
      toast.success('Promo code applied');
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Invalid promo code');
    },
  });

  return {
    cart,
    isLoading,
    itemCount: cart?.data?.item_count || 0,
    total: cart?.data?.total || 0,
    addToCart: addToCartMutation.mutate,
    isAddingToCart: addToCartMutation.isPending,
    updateCartItem: updateCartItemMutation.mutate,
    isUpdatingCartItem: updateCartItemMutation.isPending,
    removeFromCart: removeFromCartMutation.mutate,
    isRemovingFromCart: removeFromCartMutation.isPending,
    clearCart: clearCartMutation.mutate,
    isClearingCart: clearCartMutation.isPending,
    applyPromoCode: applyPromoCodeMutation.mutate,
    isApplyingPromoCode: applyPromoCodeMutation.isPending,
  };
}
