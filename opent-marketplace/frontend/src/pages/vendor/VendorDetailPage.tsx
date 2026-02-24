import { useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { Star, Clock, MapPin, Phone, Globe, Heart, Share2, Info } from 'lucide-react';
import { Button } from '@components/common/Button';
import { useVendor, useVendorProducts } from '@hooks/useVendors';
import { SkeletonCard, SkeletonText } from '@components/common/LoadingSpinner';
import { formatCurrency } from '@utils/format';
import { cn } from '@utils/cn';

export default function VendorDetailPage() {
  const { slug } = useParams<{ slug: string }>();
  const [activeCategory, setActiveCategory] = useState<string>('');
  const [isFavorite, setIsFavorite] = useState(false);

  const { data: vendor, isLoading: vendorLoading } = useVendor(slug || '');
  const { data: products, isLoading: productsLoading } = useVendorProducts(
    vendor?.data?.id || '',
    { category: activeCategory }
  );

  if (vendorLoading) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        <div className="h-64 rounded-xl bg-gray-200" />
        <div className="mt-8">
          <SkeletonText lines={4} />
        </div>
      </div>
    );
  }

  if (!vendor?.data) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-16 text-center sm:px-6 lg:px-8">
        <h1 className="text-2xl font-bold text-gray-900">Vendor not found</h1>
        <p className="mt-2 text-gray-600">
          The vendor you're looking for doesn't exist.
        </p>
        <Link to="/vendors" className="mt-4 inline-block text-primary-600 hover:underline">
          Browse all vendors
        </Link>
      </div>
    );
  }

  const v = vendor.data;

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Banner */}
      <div className="relative h-48 sm:h-64">
        <img
          src={v.banner_url || '/placeholder-banner.jpg'}
          alt={v.business_name}
          className="h-full w-full object-cover"
        />
        <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent" />
      </div>

      {/* Content */}
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="relative -mt-16 flex flex-col gap-6 pb-8 sm:flex-row sm:items-end">
          {/* Logo */}
          <div className="h-32 w-32 overflow-hidden rounded-xl border-4 border-white bg-white shadow-lg">
            <img
              src={v.logo_url || '/placeholder-vendor.jpg'}
              alt={v.business_name}
              className="h-full w-full object-cover"
            />
          </div>

          {/* Info */}
          <div className="flex-1">
            <div className="flex flex-wrap items-center gap-3">
              <h1 className="text-2xl font-bold text-white sm:text-3xl">
                {v.business_name}
              </h1>
              {v.is_verified && (
                <span className="rounded-full bg-blue-500 px-2 py-0.5 text-xs font-medium text-white">
                  Verified
                </span>
              )}
            </div>
            <p className="mt-1 text-white/90">{v.categories?.join(', ')}</p>
            <div className="mt-2 flex flex-wrap items-center gap-4 text-sm text-white/80">
              <span className="flex items-center gap-1">
                <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
                {v.rating.toFixed(1)} ({v.review_count} reviews)
              </span>
              <span className="flex items-center gap-1">
                <Clock className="h-4 w-4" />
                {v.estimated_delivery_time}
              </span>
              <span className="flex items-center gap-1">
                <MapPin className="h-4 w-4" />
                {v.address?.city}
              </span>
            </div>
          </div>

          {/* Actions */}
          <div className="flex gap-2">
            <button
              onClick={() => setIsFavorite(!isFavorite)}
              className={cn(
                'rounded-lg p-2 transition-colors',
                isFavorite
                  ? 'bg-red-50 text-red-500'
                  : 'bg-white/10 text-white hover:bg-white/20'
              )}
            >
              <Heart className={cn('h-5 w-5', isFavorite && 'fill-current')} />
            </button>
            <button className="rounded-lg bg-white/10 p-2 text-white hover:bg-white/20">
              <Share2 className="h-5 w-5" />
            </button>
          </div>
        </div>

        <div className="grid gap-8 lg:grid-cols-3">
          {/* Main Content */}
          <div className="lg:col-span-2">
            {/* Category Tabs */}
            <div className="sticky top-16 z-30 -mx-4 bg-white px-4 py-3 shadow-sm sm:mx-0 sm:rounded-lg sm:px-6">
              <div className="flex gap-2 overflow-x-auto pb-2">
                <button
                  onClick={() => setActiveCategory('')}
                  className={cn(
                    'whitespace-nowrap rounded-full px-4 py-2 text-sm font-medium transition-colors',
                    !activeCategory
                      ? 'bg-primary-600 text-white'
                      : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                  )}
                >
                  All Items
                </button>
                {v.categories?.map((category: string) => (
                  <button
                    key={category}
                    onClick={() => setActiveCategory(category)}
                    className={cn(
                      'whitespace-nowrap rounded-full px-4 py-2 text-sm font-medium transition-colors',
                      activeCategory === category
                        ? 'bg-primary-600 text-white'
                        : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                    )}
                  >
                    {category}
                  </button>
                ))}
              </div>
            </div>

            {/* Products */}
            <div className="mt-6 space-y-4">
              {productsLoading ? (
                Array.from({ length: 4 }).map((_, i) => (
                  <SkeletonCard key={i} />
                ))
              ) : (
                products?.data?.items?.map((product: any) => (
                  <ProductItem key={product.id} product={product} />
                ))
              )}
            </div>
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Info Card */}
            <div className="rounded-xl bg-white p-6 shadow-sm">
              <h3 className="font-semibold text-gray-900">About</h3>
              <p className="mt-2 text-sm text-gray-600">
                {v.business_description}
              </p>

              <div className="mt-4 space-y-3">
                <div className="flex items-center gap-3 text-sm">
                  <MapPin className="h-4 w-4 text-gray-400" />
                  <span>{v.address?.street_address}, {v.address?.city}</span>
                </div>
                <div className="flex items-center gap-3 text-sm">
                  <Phone className="h-4 w-4 text-gray-400" />
                  <span>{v.phone}</span>
                </div>
                {v.website && (
                  <div className="flex items-center gap-3 text-sm">
                    <Globe className="h-4 w-4 text-gray-400" />
                    <a
                      href={v.website}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-primary-600 hover:underline"
                    >
                      Website
                    </a>
                  </div>
                )}
              </div>
            </div>

            {/* Hours Card */}
            <div className="rounded-xl bg-white p-6 shadow-sm">
              <h3 className="font-semibold text-gray-900">Business Hours</h3>
              <div className="mt-4 space-y-2">
                {Object.entries(v.business_hours || {}).map(([day, schedule]: [string, any]) => (
                  <div key={day} className="flex justify-between text-sm">
                    <span className="capitalize text-gray-600">{day}</span>
                    <span className={schedule.is_open ? 'text-gray-900' : 'text-gray-400'}>
                      {schedule.is_open
                        ? `${schedule.open_time} - ${schedule.close_time}`
                        : 'Closed'}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

function ProductItem({ product }: { product: any }) {
  return (
    <div className="flex gap-4 rounded-xl bg-white p-4 shadow-sm">
      <div className="h-24 w-24 shrink-0 overflow-hidden rounded-lg bg-gray-100">
        <img
          src={product.images?.[0]?.url || '/placeholder-product.jpg'}
          alt={product.name}
          className="h-full w-full object-cover"
        />
      </div>
      <div className="flex flex-1 flex-col justify-between">
        <div>
          <h4 className="font-medium text-gray-900">{product.name}</h4>
          <p className="mt-1 line-clamp-2 text-sm text-gray-600">
            {product.short_description || product.description}
          </p>
        </div>
        <div className="flex items-center justify-between">
          <span className="text-lg font-semibold text-gray-900">
            {formatCurrency(product.base_price)}
          </span>
          <Button size="sm">Add to Cart</Button>
        </div>
      </div>
    </div>
  );
}
