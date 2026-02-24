import { useState } from 'react';
import { Link } from 'react-router-dom';
import { MapPin, Star, Clock, Search, Filter } from 'lucide-react';
import { Button } from '@components/common/Button';
import { Input } from '@components/common/Input';
import { useVendors } from '@hooks/useVendors';
import { useDebounce } from '@hooks/useDebounce';
import { SkeletonCard } from '@components/common/LoadingSpinner';
import { cn } from '@utils/cn';

export default function VendorListPage() {
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState<string>('');
  const debouncedSearch = useDebounce(searchQuery, 500);

  const { data: vendors, isLoading } = useVendors({
    query: debouncedSearch,
    category: selectedCategory,
    per_page: 20,
  });

  const categories = [
    { id: '', name: 'All Categories' },
    { id: 'food', name: 'Food & Beverages' },
    { id: 'grocery', name: 'Grocery' },
    { id: 'bakery', name: 'Bakery' },
    { id: 'flowers', name: 'Flowers' },
    { id: 'pharmacy', name: 'Pharmacy' },
  ];

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Browse Vendors</h1>
        <p className="mt-2 text-gray-600">
          Discover local vendors in your neighborhood
        </p>
      </div>

      {/* Filters */}
      <div className="mb-8 flex flex-col gap-4 sm:flex-row">
        <div className="flex-1">
          <Input
            placeholder="Search vendors..."
            leftIcon={<Search className="h-4 w-4" />}
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            fullWidth
          />
        </div>
        <div className="flex gap-2 overflow-x-auto pb-2">
          {categories.map((category) => (
            <button
              key={category.id}
              onClick={() => setSelectedCategory(category.id)}
              className={cn(
                'whitespace-nowrap rounded-full px-4 py-2 text-sm font-medium transition-colors',
                selectedCategory === category.id
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
              )}
            >
              {category.name}
            </button>
          ))}
        </div>
      </div>

      {/* Vendors Grid */}
      {isLoading ? (
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {Array.from({ length: 6 }).map((_, i) => (
            <SkeletonCard key={i} />
          ))}
        </div>
      ) : vendors?.data?.items?.length === 0 ? (
        <div className="flex flex-col items-center justify-center py-16 text-center">
          <div className="rounded-full bg-gray-100 p-4">
            <Search className="h-8 w-8 text-gray-400" />
          </div>
          <h3 className="mt-4 text-lg font-medium text-gray-900">
            No vendors found
          </h3>
          <p className="mt-2 text-gray-600">
            Try adjusting your search or filters
          </p>
        </div>
      ) : (
        <div className="grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {vendors?.data?.items?.map((vendor) => (
            <VendorCard key={vendor.id} vendor={vendor} />
          ))}
        </div>
      )}
    </div>
  );
}

function VendorCard({ vendor }: { vendor: any }) {
  return (
    <Link
      to={`/vendors/${vendor.slug}`}
      className="group rounded-xl bg-white p-4 shadow-sm ring-1 ring-gray-100 transition-all hover:shadow-md"
    >
      {/* Banner */}
      <div className="relative h-32 overflow-hidden rounded-lg bg-gray-100">
        <img
          src={vendor.banner_url || '/placeholder-banner.jpg'}
          alt={vendor.business_name}
          className="h-full w-full object-cover transition-transform group-hover:scale-105"
        />
        <div className="absolute bottom-2 left-2">
          <div className="h-16 w-16 overflow-hidden rounded-lg border-2 border-white bg-white shadow-sm">
            <img
              src={vendor.logo_url || '/placeholder-vendor.jpg'}
              alt={vendor.business_name}
              className="h-full w-full object-cover"
            />
          </div>
        </div>
        {vendor.is_featured && (
          <span className="absolute right-2 top-2 rounded-full bg-primary-600 px-2 py-1 text-xs font-medium text-white">
            Featured
          </span>
        )}
      </div>

      {/* Info */}
      <div className="mt-12">
        <h3 className="text-lg font-semibold text-gray-900 group-hover:text-primary-600">
          {vendor.business_name}
        </h3>
        <p className="mt-1 text-sm text-gray-500 line-clamp-2">
          {vendor.business_description}
        </p>

        <div className="mt-3 flex items-center gap-4 text-sm text-gray-600">
          <span className="flex items-center gap-1">
            <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
            {vendor.rating.toFixed(1)}
          </span>
          <span className="flex items-center gap-1">
            <Clock className="h-4 w-4" />
            {vendor.estimated_delivery_time}
          </span>
        </div>

        <div className="mt-3 flex flex-wrap gap-2">
          {vendor.categories?.slice(0, 3).map((category: string) => (
            <span
              key={category}
              className="rounded-full bg-gray-100 px-2 py-1 text-xs text-gray-600"
            >
              {category}
            </span>
          ))}
        </div>

        <div className="mt-4 flex items-center justify-between border-t border-gray-100 pt-4">
          <span className="text-sm text-gray-600">
            Min. order: ${vendor.minimum_order_amount}
          </span>
          <Button size="sm" variant="outline">
            View Menu
          </Button>
        </div>
      </div>
    </Link>
  );
}
