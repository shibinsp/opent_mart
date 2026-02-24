import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import toast from 'react-hot-toast';
import { orderService } from '@services/order.service';
import { QUERY_KEYS } from '@utils/constants';
import type { CreateOrderData } from '@services/order.service';

export function useOrders(options: { page?: number; per_page?: number; status?: string } = {}) {
  const { page = 1, per_page = 10, status } = options;

  return useQuery({
    queryKey: [QUERY_KEYS.ORDERS.ALL, { page, per_page, status }],
    queryFn: () =>
      orderService.getOrders({
        page,
        per_page,
        status,
      }),
  });
}

export function useOrder(orderId: string) {
  return useQuery({
    queryKey: [QUERY_KEYS.ORDERS.DETAIL, orderId],
    queryFn: () => orderService.getOrderById(orderId),
    enabled: !!orderId,
  });
}

export function useOrderTracking(orderId: string) {
  return useQuery({
    queryKey: [QUERY_KEYS.ORDERS.TRACKING, orderId],
    queryFn: () => orderService.getOrderTracking(orderId),
    enabled: !!orderId,
    refetchInterval: 30000, // Refetch every 30 seconds
  });
}

export function useCreateOrder() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (data: CreateOrderData) => orderService.createOrder(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.ORDERS.ALL] });
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.CART.DETAIL] });
      toast.success('Order placed successfully!');
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Failed to place order');
    },
  });
}

export function useCancelOrder() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ orderId, reason }: { orderId: string; reason?: string }) =>
      orderService.cancelOrder(orderId, reason),
    onSuccess: (_, variables) => {
      queryClient.invalidateQueries({
        queryKey: [QUERY_KEYS.ORDERS.DETAIL, variables.orderId],
      });
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.ORDERS.ALL] });
      toast.success('Order cancelled successfully');
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Failed to cancel order');
    },
  });
}

export function useReorder() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (orderId: string) => orderService.reorder(orderId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: [QUERY_KEYS.CART.DETAIL] });
      toast.success('Items added to cart');
    },
    onError: (error: Error) => {
      toast.error(error.message || 'Failed to reorder');
    },
  });
}
