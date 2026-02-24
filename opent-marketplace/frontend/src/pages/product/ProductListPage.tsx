import { useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { Search, SlidersHorizontal, Grid3X3, List, Heart } from 'lucide-react';
import { Button } from '@components/common/Button';
import { Input } from '@components/common/Input';
import { useProducts, useCategories } from '@hooks/useProducts';
import { useDebounce } from '@hooks/useDebounce';
import { SkeletonCard } from '@components/common/LoadingSpinner';
import { formatCurrency } from '@utils/format';
import { cn } from '@utils/cn';

export default function ProductListPage() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');
  const [showFilters, setShowFilters] = useState(false);

  const initialQuery = searchParams.get('q') || '';
  const initialCategory = searchParams.get('category') || '';

  const [searchQuery, setSearchQuery] = useState(initialQuery);
  const [selectedCategory, setSelectedCategory] = useState(initialCategory);
  const [priceRange, setPriceRange] = useState<[number, number]>([0, 1000]);

  const debouncedSearch = useDebounce(searchQuery, 500);

  const { data: products, isLoading } = useProducts({
    query: debouncedSearch,
    category: selectedCategory,
    min_price: priceRange[0],
    max_price: priceRange[1],
    per_page: 24,
  });

  const { data: categories } = useCategories();

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      {/* Header */}
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">
          {selectedCategory
            ? categories?.data?.find((c: any) => c.slug === selectedCategory)?.name || 'Products'
            : 'All Products'}
        </h1>
        <p className="mt-2 text-gray-600">
          {products?.data?.meta?.total || 0} products available
        </p>
      </div>

      {/* Filters Bar */}
      <div className="mb-6 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex flex-1 gap-4">
          <Input
            placeholder="Search products..."
            leftIcon={<Search className="h-4 w-4" />}
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="max-w-sm"
          />
          <Button
            variant="outline"
            leftIcon={<SlidersHorizontal className="h-4 w-4" />}
            onClick={() => setShowFilters(!showFilters)}
          >
            Filters
          </Button>
        </div>

        <div className="flex items-center gap-2">
          <span className="text-sm text-gray-600">View:</span>
          <button
            onClick={() => setViewMode('grid')}
            className={cn(
              'rounded-lg p-2',
              viewMode === 'grid'
                ? 'bg-primary-100 text-primary-600'
                : 'text-gray-400 hover:text-gray-600'
            )}
          >
            <Grid3X3 className="h-5 w-5" />
          </button>
          <button
            onClick={() => setViewMode('list')}
            className={cn(
              'rounded-lg p-2',
              viewMode === 'list'
                ? 'bg-primary-100 text-primary-600'
                : 'text-gray-400 hover:text-gray-600'
            )}
          >
            <List className="h-5 w-5" />
          </button>
        </div>
      </div>

      <div className="flex gap-8">
        {/* Sidebar Filters */}
        {showFilters && (
          <aside className="w-64 shrink-0 space-y-6">
            {/* Categories */}
            <div>
              <h3 className="font-semibold text-gray-900">Categories</h3>
              <div className="mt-3 space-y-2">
                <label className="flex items-center gap-2">
                  <input
                    type="radio"
                    name="category"
                    checked={!selectedCategory}
                    onChange={() => setSelectedCategory('')}
                    className="h-4 w-4 text-primary-600"
                  />
                  <span className="text-sm text-gray-700">All Categories</span>
                </label>
                {categories?.data?.map((category: any) => (
                  <label key={category.id} className="flex items-center gap-2">
                    <input
                      type="radio"
                      name="category"
                      checked={selectedCategory === category.slug}
                      onChange={() => setSelectedCategory(category.slug)}
                      className="h-4 w-4 text-primary-600"
                    />
                    <span className="text-sm text-gray-700">{category.name}</span>
                  </label>
                ))}
              </div>
            </div>

            {/* Price Range */}
            <div>
              <h3 className="font-semibold text-gray-900">Price Range</h3>
              <div className="mt-3 space-y-3">
                <input
                  type="range"
                  min="0"
                  max="1000"
                  value={priceRange[1]}
                  onChange={(e) =>
                    setPriceRange([priceRange[0], parseInt(e.target.value)])
                  }
                  className="w-full"
                />
                <div className="flex items-center justify-between text-sm">
                  <span>${priceRange[0]}</span>
                  <span>${priceRange[1]}</span>
                </div>
              </div>
            </div>
          </aside>
        )}

        {/* Products */}
        <div className="flex-1">
          {isLoading ? (
            <div
              className={cn(
                'grid gap-6',
                viewMode === 'grid'
                  ? 'sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4'
                  : 'grid-cols-1'
              )}
            >
              {Array.from({ length: 8 }).map((_, i) => (
                <SkeletonCard key={i} />
              ))}
            </div>
          ) : products?.data?.items?.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-16 text-center">
              <div className="rounded-full bg-gray-100 p-4">
                <Search className="h-8 w-8 text-gray-400" />
              </div>
              <h3 className="mt-4 text-lg font-medium text-gray-900">
                No products found
              </h3>
              <p className="mt-2 text-gray-600">
                Try adjusting your search or filters
              </p>
            </div>
          ) : (
            <div
              className={cn(
                'grid gap-6',
                viewMode === 'grid'
                  ? 'sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4'
                  : 'grid-cols-1'
              )}
            >
              {products?.data?.items?.map((product: any) => (
                <ProductCard
                  key={product.id}
                  product={product}
                  viewMode={viewMode}
                />
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function ProductCard({
  product,
  viewMode,
}: {
  product: any;
  viewMode: 'grid' | 'list';
}) {
  return (
    <Link
      to={`/products/${product.slug}`}
      className={cn(
        'group relative rounded-xl bg-white shadow-sm ring-1 ring-gray-100 transition-all hover:shadow-md',
        viewMode === 'list' && 'flex gap-4'
      )}
    >
      {/* Image */}
      <div
        className={cn(
          'overflow-hidden rounded-t-xl bg-gray-100',
          viewMode === 'grid' ? 'aspect-square' : 'h-32 w-32 shrink-0 rounded-l-xl rounded-tr-none'
        )}
      >
        <img
          src={product.images?.[0]?.url || '/placeholder-product.jpg'}
          alt={product.name}
          className="h-full w-full object-cover transition-transform group-hover:scale-105"
        />
      </div>

      {/* Content */}
      <div className={cn('p-4', viewMode === 'list' && 'flex flex-1 flex-col justify-between py-2')}>
        <div>
          <p className="text-xs text-gray-500">{product.vendor_name}</p>
          <h3 className="mt-1 font-medium text-gray-900 group-hover:text-primary-600">
            {product.name}
          </h3>
          {viewMode === 'list' && (
            <p className="mt-1 line-clamp-2 text-sm text-gray-600">
              {product.short_description}
            </p>
          )}
        </div>

        <div className="mt-3 flex items-center justify-between">
          <div>
            <span className="text-lg font-semibold text-gray-900">
              {formatCurrency(product.base_price)}
            </span>
            {product.sale_price && (
              <span className="ml-2 text-sm text-gray-400 line-through">
                {formatCurrency(product.sale_price)}
              </span>
            )}
          </div>
          {product.rating > 0 && (
            <span className="flex items-center gap-1 text-sm text-gray-600">
              ★ {product.rating.toFixed(1)}
            </span>
          )}
        </div>
      </div>

      {/* Favorite Button */}
      <button
        onClick={(e) => {
          e.preventDefault();
          // Add to favorites logic
        }}
        className="absolute right-2 top-2 rounded-full bg-white/80 p-1.5 text-gray-400 opacity-0 transition-opacity hover:text-red-500 group-hover:opacity-100"
      >
        <Heart className="h-4 w-4" />
      </button>
    </Link>
  );
}
