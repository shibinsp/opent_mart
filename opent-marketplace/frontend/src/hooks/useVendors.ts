import { useQuery } from '@tanstack/react-query';
import { vendorService } from '@services/vendor.service';
import { QUERY_KEYS } from '@utils/constants';
import type { SearchFilters } from '@types/index';

interface UseVendorsOptions extends SearchFilters {
  page?: number;
  per_page?: number;
  enabled?: boolean;
}

export function useVendors(options: UseVendorsOptions = {}) {
  const { page = 1, per_page = 20, enabled = true, ...filters } = options;

  return useQuery({
    queryKey: [QUERY_KEYS.VENDORS.ALL, { page, per_page, ...filters }],
    queryFn: () =>
      vendorService.getVendors({
        page,
        per_page,
        ...filters,
      }),
    enabled,
  });
}

export function useVendor(slug: string) {
  return useQuery({
    queryKey: [QUERY_KEYS.VENDORS.DETAIL, slug],
    queryFn: () => vendorService.getVendorBySlug(slug),
    enabled: !!slug,
  });
}

export function useVendorProducts(
  vendorId: string,
  options: { page?: number; per_page?: number; category?: string } = {}
) {
  const { page = 1, per_page = 20, category } = options;

  return useQuery({
    queryKey: [QUERY_KEYS.VENDORS.PRODUCTS, vendorId, { page, per_page, category }],
    queryFn: () =>
      vendorService.getVendorProducts(vendorId, {
        page,
        per_page,
        category,
      }),
    enabled: !!vendorId,
  });
}

export function useNearbyVendors(
  latitude: number,
  longitude: number,
  radius: number = 10,
  options: { page?: number; per_page?: number } = {}
) {
  const { page = 1, per_page = 20 } = options;

  return useQuery({
    queryKey: [
      QUERY_KEYS.VENDORS.ALL,
      'nearby',
      { latitude, longitude, radius, page, per_page },
    ],
    queryFn: () =>
      vendorService.getNearbyVendors({
        latitude,
        longitude,
        radius,
        page,
        per_page,
      }),
    enabled: !!latitude && !!longitude,
  });
}
