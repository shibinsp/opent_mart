import { useQuery } from '@tanstack/react-query';
import { productService } from '@services/product.service';
import { QUERY_KEYS } from '@utils/constants';
import type { SearchFilters } from '@types/index';

interface UseProductsOptions extends SearchFilters {
  page?: number;
  per_page?: number;
  enabled?: boolean;
}

export function useProducts(options: UseProductsOptions = {}) {
  const { page = 1, per_page = 20, enabled = true, ...filters } = options;

  return useQuery({
    queryKey: [QUERY_KEYS.PRODUCTS.ALL, { page, per_page, ...filters }],
    queryFn: () =>
      productService.getProducts({
        page,
        per_page,
        ...filters,
      }),
    enabled,
  });
}

export function useProduct(slug: string) {
  return useQuery({
    queryKey: [QUERY_KEYS.PRODUCTS.DETAIL, slug],
    queryFn: () => productService.getProductBySlug(slug),
    enabled: !!slug,
  });
}

export function useCategories() {
  return useQuery({
    queryKey: [QUERY_KEYS.PRODUCTS.CATEGORIES],
    queryFn: () => productService.getCategories(),
    staleTime: 1000 * 60 * 60, // 1 hour
  });
}

export function useProductsByCategory(
  categorySlug: string,
  options: { page?: number; per_page?: number } = {}
) {
  const { page = 1, per_page = 20 } = options;

  return useQuery({
    queryKey: [QUERY_KEYS.PRODUCTS.ALL, 'category', categorySlug, { page, per_page }],
    queryFn: () =>
      productService.getProductsByCategory(categorySlug, {
        page,
        per_page,
      }),
    enabled: !!categorySlug,
  });
}

export function useProductSearch(
  query: string,
  options: UseProductsOptions = {}
) {
  const { page = 1, per_page = 20, enabled = true, ...filters } = options;

  return useQuery({
    queryKey: [QUERY_KEYS.PRODUCTS.SEARCH, query, { page, per_page, ...filters }],
    queryFn: () =>
      productService.searchProducts(query, {
        page,
        per_page,
        ...filters,
      }),
    enabled: enabled && !!query && query.length >= 2,
  });
}

export function useFeaturedProducts(limit: number = 8) {
  return useQuery({
    queryKey: [QUERY_KEYS.PRODUCTS.ALL, 'featured', { limit }],
    queryFn: () => productService.getFeaturedProducts({ limit }),
    staleTime: 1000 * 60 * 5, // 5 minutes
  });
}

export function useRelatedProducts(productId: string, limit: number = 4) {
  return useQuery({
    queryKey: [QUERY_KEYS.PRODUCTS.DETAIL, productId, 'related', { limit }],
    queryFn: () => productService.getRelatedProducts(productId, { limit }),
    enabled: !!productId,
  });
}
