import { Link } from 'react-router-dom';
import { ArrowRight, Store, Truck, Shield, Clock } from 'lucide-react';
import { Button } from '@components/common/Button';
import { useFeaturedProducts } from '@hooks/useProducts';
import { useVendors } from '@hooks/useVendors';
import { SkeletonCard } from '@components/common/LoadingSpinner';
import { formatCurrency } from '@utils/format';

export default function HomePage() {
  const { data: featuredProducts, isLoading: productsLoading } = useFeaturedProducts(8);
  const { data: vendors, isLoading: vendorsLoading } = useVendors({ per_page: 6 });

  return (
    <div className="space-y-16 pb-16">
      {/* Hero Section */}
      <section className="relative bg-gradient-to-br from-primary-600 to-primary-800 py-20 text-white">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="max-w-2xl">
            <h1 className="text-4xl font-bold leading-tight md:text-5xl lg:text-6xl">
              Discover Local Vendors Near You
            </h1>
            <p className="mt-6 text-lg text-primary-100">
              Support your local community by shopping from neighborhood vendors.
              Fresh products, fast delivery, and a personal touch.
            </p>
            <div className="mt-8 flex flex-wrap gap-4">
              <Button
                size="lg"
                rightIcon={<ArrowRight className="h-5 w-5" />}
                onClick={() => window.location.href = '/vendors'}
              >
                Browse Vendors
              </Button>
              <Button
                variant="outline"
                size="lg"
                className="border-white text-white hover:bg-white hover:text-primary-600"
                onClick={() => window.location.href = '/products'}
              >
                Shop Products
              </Button>
            </div>
          </div>
        </div>
        
        {/* Decorative elements */}
        <div className="absolute right-0 top-0 h-full w-1/3 opacity-10">
          <svg viewBox="0 0 200 200" className="h-full w-full">
            <circle cx="100" cy="100" r="80" fill="currentColor" />
            <circle cx="150" cy="50" r="40" fill="currentColor" />
            <circle cx="50" cy="150" r="30" fill="currentColor" />
          </svg>
        </div>
      </section>

      {/* Features Section */}
      <section className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="grid gap-8 md:grid-cols-2 lg:grid-cols-4">
          <FeatureCard
            icon={<Store className="h-6 w-6" />}
            title="Local Vendors"
            description="Support businesses in your community"
          />
          <FeatureCard
            icon={<Truck className="h-6 w-6" />}
            title="Fast Delivery"
            description="Same-day delivery from local vendors"
          />
          <FeatureCard
            icon={<Shield className="h-6 w-6" />}
            title="Secure Payments"
            description="Safe and encrypted transactions"
          />
          <FeatureCard
            icon={<Clock className="h-6 w-6" />}
            title="Real-time Tracking"
            description="Track your orders in real-time"
          />
        </div>
      </section>

      {/* Featured Products */}
      <section className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between">
          <h2 className="text-2xl font-bold text-gray-900">Featured Products</h2>
          <Link
            to="/products"
            className="flex items-center gap-1 text-sm font-medium text-primary-600 hover:text-primary-700"
          >
            View All
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
        
        <div className="mt-6 grid gap-6 sm:grid-cols-2 lg:grid-cols-4">
          {productsLoading ? (
            Array.from({ length: 4 }).map((_, i) => <SkeletonCard key={i} />)
          ) : (
            featuredProducts?.data?.map((product) => (
              <ProductCard key={product.id} product={product} />
            ))
          )}
        </div>
      </section>

      {/* Featured Vendors */}
      <section className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between">
          <h2 className="text-2xl font-bold text-gray-900">Featured Vendors</h2>
          <Link
            to="/vendors"
            className="flex items-center gap-1 text-sm font-medium text-primary-600 hover:text-primary-700"
          >
            View All
            <ArrowRight className="h-4 w-4" />
          </Link>
        </div>
        
        <div className="mt-6 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {vendorsLoading ? (
            Array.from({ length: 3 }).map((_, i) => <SkeletonCard key={i} />)
          ) : (
            vendors?.data?.items?.map((vendor) => (
              <VendorCard key={vendor.id} vendor={vendor} />
            ))
          )}
        </div>
      </section>

      {/* CTA Section */}
      <section className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="rounded-2xl bg-primary-600 px-6 py-16 text-center text-white sm:px-12">
          <h2 className="text-3xl font-bold">Become a Vendor</h2>
          <p className="mx-auto mt-4 max-w-xl text-lg text-primary-100">
            Join our marketplace and reach thousands of customers in your area.
            Start selling your products today.
          </p>
          <Button
            size="lg"
            variant="outline"
            className="mt-8 border-white text-white hover:bg-white hover:text-primary-600"
          >
            Get Started
          </Button>
        </div>
      </section>
    </div>
  );
}

function FeatureCard({
  icon,
  title,
  description,
}: {
  icon: React.ReactNode;
  title: string;
  description: string;
}) {
  return (
    <div className="rounded-xl bg-white p-6 shadow-sm ring-1 ring-gray-100">
      <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-primary-100 text-primary-600">
        {icon}
      </div>
      <h3 className="mt-4 text-lg font-semibold text-gray-900">{title}</h3>
      <p className="mt-2 text-sm text-gray-600">{description}</p>
    </div>
  );
}

function ProductCard({ product }: { product: any }) {
  return (
    <Link
      to={`/products/${product.slug}`}
      className="group rounded-xl bg-white p-4 shadow-sm ring-1 ring-gray-100 transition-shadow hover:shadow-md"
    >
      <div className="aspect-square overflow-hidden rounded-lg bg-gray-100">
        <img
          src={product.images?.[0]?.url || '/placeholder-product.jpg'}
          alt={product.name}
          className="h-full w-full object-cover transition-transform group-hover:scale-105"
        />
      </div>
      <div className="mt-4">
        <p className="text-sm text-gray-500">{product.vendor_name}</p>
        <h3 className="mt-1 font-medium text-gray-900 group-hover:text-primary-600">
          {product.name}
        </h3>
        <div className="mt-2 flex items-center justify-between">
          <span className="text-lg font-semibold text-gray-900">
            {formatCurrency(product.base_price)}
          </span>
          {product.rating > 0 && (
            <span className="flex items-center gap-1 text-sm text-gray-600">
              ★ {product.rating.toFixed(1)}
            </span>
          )}
        </div>
      </div>
    </Link>
  );
}

function VendorCard({ vendor }: { vendor: any }) {
  return (
    <Link
      to={`/vendors/${vendor.slug}`}
      className="group rounded-xl bg-white p-4 shadow-sm ring-1 ring-gray-100 transition-shadow hover:shadow-md"
    >
      <div className="flex items-center gap-4">
        <div className="h-16 w-16 overflow-hidden rounded-lg bg-gray-100">
          <img
            src={vendor.logo_url || '/placeholder-vendor.jpg'}
            alt={vendor.business_name}
            className="h-full w-full object-cover"
          />
        </div>
        <div className="flex-1">
          <h3 className="font-semibold text-gray-900 group-hover:text-primary-600">
            {vendor.business_name}
          </h3>
          <p className="text-sm text-gray-500">{vendor.categories?.join(', ')}</p>
          <div className="mt-1 flex items-center gap-2 text-sm">
            <span className="flex items-center gap-1 text-yellow-500">
              ★ {vendor.rating.toFixed(1)}
            </span>
            <span className="text-gray-400">({vendor.review_count} reviews)</span>
          </div>
        </div>
      </div>
      <div className="mt-4 flex items-center justify-between text-sm">
        <span className="text-gray-600">
          {vendor.accepts_delivery ? 'Delivery Available' : 'Pickup Only'}
        </span>
        <span className="font-medium text-primary-600">
          {vendor.estimated_delivery_time}
        </span>
      </div>
    </Link>
  );
}
