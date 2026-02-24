import { motion } from 'framer-motion';
import { cn } from '@utils/cn';

interface SkeletonProps {
  className?: string;
  variant?: 'text' | 'circular' | 'rectangular' | 'rounded';
  width?: string | number;
  height?: string | number;
  animation?: 'pulse' | 'wave' | 'none';
}

export function Skeleton({
  className,
  variant = 'text',
  width,
  height,
  animation = 'pulse',
}: SkeletonProps) {
  const baseStyles = 'bg-gray-200';
  
  const variantStyles = {
    text: 'rounded',
    circular: 'rounded-full',
    rectangular: 'rounded-none',
    rounded: 'rounded-lg',
  };

  const animationStyles = {
    pulse: 'animate-pulse',
    wave: 'skeleton-wave',
    none: '',
  };

  const style: React.CSSProperties = {};
  if (width) style.width = typeof width === 'number' ? `${width}px` : width;
  if (height) style.height = typeof height === 'number' ? `${height}px` : height;

  return (
    <div
      className={cn(
        baseStyles,
        variantStyles[variant],
        animationStyles[animation],
        className
      )}
      style={style}
    />
  );
}

// Product Card Skeleton
interface ProductCardSkeletonProps {
  variant?: 'default' | 'compact' | 'horizontal';
  className?: string;
}

export function ProductCardSkeleton({
  variant = 'default',
  className,
}: ProductCardSkeletonProps) {
  if (variant === 'horizontal') {
    return (
      <div
        className={cn(
          'flex gap-4 p-4 bg-white rounded-xl border border-gray-100',
          className
        )}
      >
        <Skeleton variant="rounded" width={96} height={96} />
        <div className="flex-1 space-y-3">
          <Skeleton width="70%" height={20} />
          <Skeleton width="40%" height={16} />
          <div className="flex items-center gap-2">
            <Skeleton width={60} height={24} />
            <Skeleton width={50} height={16} />
          </div>
        </div>
      </div>
    );
  }

  if (variant === 'compact') {
    return (
      <div
        className={cn(
          'bg-white rounded-xl border border-gray-100 overflow-hidden',
          className
        )}
      >
        <Skeleton variant="rectangular" width="100%" className="aspect-square" />
        <div className="p-3 space-y-2">
          <Skeleton width="90%" height={16} />
          <div className="flex items-center justify-between">
            <Skeleton width={50} height={20} />
            <Skeleton variant="rounded" width={32} height={32} />
          </div>
        </div>
      </div>
    );
  }

  // Default variant
  return (
    <div
      className={cn(
        'bg-white rounded-2xl border border-gray-100 overflow-hidden',
        className
      )}
    >
      <Skeleton variant="rectangular" width="100%" className="aspect-[4/3]" />
      <div className="p-4 space-y-3">
        <Skeleton width="85%" height={20} />
        <Skeleton width="60%" height={16} />
        <div className="flex flex-wrap gap-1.5 pt-1">
          <Skeleton variant="rounded" width={60} height={20} />
          <Skeleton variant="rounded" width={50} height={20} />
        </div>
        <div className="flex items-center justify-between pt-2">
          <div className="space-y-1">
            <Skeleton width={80} height={24} />
            <Skeleton width={40} height={14} />
          </div>
          <Skeleton variant="rounded" width={80} height={36} />
        </div>
      </div>
    </div>
  );
}

// Vendor Card Skeleton
interface VendorCardSkeletonProps {
  variant?: 'default' | 'compact' | 'featured';
  className?: string;
}

export function VendorCardSkeleton({
  variant = 'default',
  className,
}: VendorCardSkeletonProps) {
  if (variant === 'compact') {
    return (
      <div
        className={cn(
          'flex items-center gap-4 p-4 bg-white rounded-xl border border-gray-100',
          className
        )}
      >
        <Skeleton variant="rounded" width={64} height={64} />
        <div className="flex-1 space-y-2">
          <div className="flex items-center gap-2">
            <Skeleton width="60%" height={18} />
            <Skeleton variant="circular" width={16} height={16} />
          </div>
          <Skeleton width="40%" height={14} />
        </div>
      </div>
    );
  }

  if (variant === 'featured') {
    return (
      <div
        className={cn(
          'bg-white rounded-3xl border border-gray-100 overflow-hidden',
          className
        )}
      >
        <Skeleton variant="rectangular" width="100%" height={192} />
        <div className="p-4 space-y-4">
          <div className="flex items-center gap-3">
            <Skeleton variant="rounded" width={64} height={64} className="-mt-10" />
            <div className="flex-1 space-y-2">
              <Skeleton width="70%" height={20} />
              <Skeleton width="50%" height={14} />
            </div>
          </div>
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Skeleton variant="rounded" width={50} height={28} />
              <Skeleton width={60} height={16} />
            </div>
            <Skeleton variant="rounded" width={80} height={24} />
          </div>
        </div>
      </div>
    );
  }

  // Default variant
  return (
    <div
      className={cn(
        'bg-white rounded-2xl border border-gray-100 overflow-hidden',
        className
      )}
    >
      <Skeleton variant="rectangular" width="100%" height={176} />
      <div className="pt-8 pb-4 px-4 space-y-3">
        <div className="flex items-start gap-2">
          <Skeleton
            variant="rounded"
            width={56}
            height={56}
            className="-mt-10 mr-2"
          />
          <div className="flex-1 space-y-2">
            <div className="flex items-center gap-2">
              <Skeleton width="70%" height={18} />
              <Skeleton variant="circular" width={16} height={16} />
            </div>
            <Skeleton width="60%" height={14} />
          </div>
        </div>
        <div className="flex items-center gap-4 pt-1">
          <Skeleton width={60} height={18} />
          <Skeleton width={70} height={18} />
          <Skeleton width={50} height={18} />
        </div>
        <div className="pt-3 border-t border-gray-100 flex items-center justify-between">
          <Skeleton width={100} height={16} />
          <Skeleton width={80} height={16} />
        </div>
      </div>
    </div>
  );
}

// Product Detail Page Skeleton
export function ProductDetailSkeleton({ className }: { className?: string }) {
  return (
    <div className={cn('space-y-6', className)}>
      {/* Breadcrumbs */}
      <div className="flex items-center gap-2">
        <Skeleton width={60} height={16} />
        <Skeleton variant="circular" width={16} height={16} />
        <Skeleton width={80} height={16} />
        <Skeleton variant="circular" width={16} height={16} />
        <Skeleton width={100} height={16} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Image Gallery */}
        <div className="space-y-4">
          <Skeleton variant="rounded" width="100%" className="aspect-square" />
          <div className="flex gap-2">
            {[...Array(4)].map((_, i) => (
              <Skeleton key={i} variant="rounded" width={80} height={80} />
            ))}
          </div>
        </div>

        {/* Product Info */}
        <div className="space-y-6">
          <div className="space-y-3">
            <Skeleton width="30%" height={20} />
            <Skeleton width="90%" height={32} />
            <div className="flex items-center gap-2">
              <Skeleton variant="rounded" width={60} height={28} />
              <Skeleton width={80} height={16} />
            </div>
          </div>

          <div className="flex items-baseline gap-3">
            <Skeleton width={120} height={36} />
            <Skeleton width={80} height={20} />
            <Skeleton variant="rounded" width={60} height={24} />
          </div>

          <div className="space-y-2">
            <Skeleton width="100%" height={16} />
            <Skeleton width="90%" height={16} />
            <Skeleton width="95%" height={16} />
          </div>

          <div className="flex gap-3 pt-4">
            <Skeleton variant="rounded" width={140} height={48} />
            <Skeleton variant="rounded" width={140} height={48} />
          </div>

          <div className="border-t border-gray-100 pt-6 space-y-3">
            <Skeleton width="40%" height={18} />
            <div className="grid grid-cols-2 gap-3">
              <Skeleton width="80%" height={16} />
              <Skeleton width="70%" height={16} />
              <Skeleton width="60%" height={16} />
              <Skeleton width="75%" height={16} />
            </div>
          </div>
        </div>
      </div>

      {/* Reviews Section */}
      <div className="border-t border-gray-100 pt-8 space-y-6">
        <Skeleton width={200} height={28} />
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <Skeleton variant="rounded" width="100%" height={200} />
          <div className="md:col-span-2 space-y-4">
            {[...Array(3)].map((_, i) => (
              <div key={i} className="p-4 border border-gray-100 rounded-xl space-y-3">
                <div className="flex items-center gap-3">
                  <Skeleton variant="circular" width={40} height={40} />
                  <div className="flex-1">
                    <Skeleton width={120} height={16} />
                    <Skeleton width={80} height={14} />
                  </div>
                </div>
                <Skeleton width="100%" height={14} />
                <Skeleton width="90%" height={14} />
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

// Vendor Detail Page Skeleton
export function VendorDetailSkeleton({ className }: { className?: string }) {
  return (
    <div className={cn('space-y-6', className)}>
      {/* Banner */}
      <Skeleton variant="rectangular" width="100%" height={200} />

      {/* Vendor Info */}
      <div className="px-4 -mt-16 relative z-10">
        <div className="bg-white rounded-2xl shadow-lg p-6">
          <div className="flex flex-col md:flex-row gap-6">
            <Skeleton variant="rounded" width={120} height={120} className="-mt-16" />
            <div className="flex-1 space-y-3">
              <div className="flex items-center gap-2">
                <Skeleton width="50%" height={28} />
                <Skeleton variant="circular" width={24} height={24} />
              </div>
              <Skeleton width="70%" height={16} />
              <div className="flex items-center gap-4 pt-2">
                <Skeleton variant="rounded" width={80} height={28} />
                <Skeleton width={100} height={16} />
                <Skeleton width={80} height={16} />
              </div>
            </div>
            <div className="flex gap-2">
              <Skeleton variant="rounded" width={100} height={40} />
              <Skeleton variant="rounded" width={40} height={40} />
            </div>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Sidebar */}
        <div className="space-y-4">
          <Skeleton variant="rounded" width="100%" height={200} />
          <Skeleton variant="rounded" width="100%" height={150} />
        </div>

        {/* Products */}
        <div className="lg:col-span-2">
          <div className="flex items-center justify-between mb-4">
            <Skeleton width={150} height={24} />
            <Skeleton variant="rounded" width={120} height={36} />
          </div>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
            {[...Array(6)].map((_, i) => (
              <ProductCardSkeleton key={i} variant="compact" />
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

// Category Grid Skeleton
export function CategoryGridSkeleton({
  count = 8,
  className,
}: {
  count?: number;
  className?: string;
}) {
  return (
    <div
      className={cn(
        'grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-4 sm:gap-6',
        className
      )}
    >
      {[...Array(count)].map((_, i) => (
        <div
          key={i}
          className="p-6 rounded-2xl bg-gray-50 space-y-4 flex flex-col items-center"
        >
          <Skeleton variant="rounded" width={64} height={64} />
          <Skeleton width={80} height={18} />
          <Skeleton width="60%" height={14} />
        </div>
      ))}
    </div>
  );
}

// Cart Skeleton
export function CartSkeleton({ className }: { className?: string }) {
  return (
    <div className={cn('space-y-4', className)}>
      {/* Vendor Header */}
      <div className="flex items-center gap-2 p-3 bg-gray-50 rounded-xl">
        <Skeleton variant="circular" width={20} height={20} />
        <Skeleton width={120} height={18} />
        <Skeleton width={80} height={16} className="ml-auto" />
      </div>

      {/* Cart Items */}
      {[...Array(3)].map((_, i) => (
        <div
          key={i}
          className="flex gap-4 p-4 rounded-xl bg-gray-50"
        >
          <Skeleton variant="rounded" width={80} height={80} />
          <div className="flex-1 space-y-2">
            <Skeleton width="80%" height={18} />
            <Skeleton width="40%" height={14} />
            <Skeleton width={60} height={16} />
          </div>
          <div className="flex flex-col items-end justify-between">
            <Skeleton variant="circular" width={24} height={24} />
            <Skeleton variant="rounded" width={100} height={36} />
          </div>
        </div>
      ))}

      {/* Summary */}
      <div className="border-t border-gray-100 pt-4 space-y-3">
        <div className="flex justify-between">
          <Skeleton width={80} height={16} />
          <Skeleton width={60} height={16} />
        </div>
        <div className="flex justify-between">
          <Skeleton width={80} height={16} />
          <Skeleton width={60} height={16} />
        </div>
        <div className="flex justify-between pt-2">
          <Skeleton width={60} height={20} />
          <Skeleton width={80} height={20} />
        </div>
        <Skeleton variant="rounded" width="100%" height={48} />
      </div>
    </div>
  );
}

// Search Results Skeleton
export function SearchResultsSkeleton({ count = 5 }: { count?: number }) {
  return (
    <div className="space-y-2">
      {[...Array(count)].map((_, i) => (
        <div
          key={i}
          className="flex items-center gap-3 p-3 rounded-xl hover:bg-gray-50"
        >
          <Skeleton variant="rounded" width={40} height={40} />
          <div className="flex-1 space-y-1">
            <Skeleton width="60%" height={16} />
            <Skeleton width="40%" height={12} />
          </div>
          <Skeleton variant="circular" width={16} height={16} />
        </div>
      ))}
    </div>
  );
}

// Hero Section Skeleton
export function HeroSkeleton({ className }: { className?: string }) {
  return (
    <div
      className={cn(
        'relative min-h-[500px] flex items-center justify-center overflow-hidden bg-gray-100',
        className
      )}
    >
      <div className="w-full max-w-4xl mx-auto px-4 py-16 space-y-8">
        {/* Badge */}
        <div className="flex justify-center">
          <Skeleton variant="rounded" width={200} height={32} />
        </div>

        {/* Headline */}
        <div className="space-y-2 text-center">
          <Skeleton width="60%" height={40} className="mx-auto" />
          <Skeleton width="40%" height={40} className="mx-auto" />
        </div>

        {/* Subheadline */}
        <Skeleton width="80%" height={20} className="mx-auto" />

        {/* Search Bar */}
        <Skeleton variant="rounded" width="100%" height={60} className="max-w-2xl mx-auto" />

        {/* Categories */}
        <div className="flex justify-center gap-4">
          {[...Array(3)].map((_, i) => (
            <div key={i} className="flex flex-col items-center gap-2">
              <Skeleton variant="rounded" width={64} height={64} />
              <Skeleton width={60} height={14} />
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

// Order List Skeleton
export function OrderListSkeleton({ count = 3 }: { count?: number }) {
  return (
    <div className="space-y-4">
      {[...Array(count)].map((_, i) => (
        <div
          key={i}
          className="p-4 bg-white rounded-xl border border-gray-100 space-y-4"
        >
          <div className="flex items-center justify-between">
            <Skeleton width={120} height={18} />
            <Skeleton variant="rounded" width={80} height={24} />
          </div>
          <div className="flex gap-4">
            <Skeleton variant="rounded" width={80} height={80} />
            <div className="flex-1 space-y-2">
              <Skeleton width="70%" height={16} />
              <Skeleton width="40%" height={14} />
              <Skeleton width={60} height={16} />
            </div>
          </div>
          <div className="flex items-center justify-between pt-2 border-t border-gray-100">
            <Skeleton width={100} height={16} />
            <Skeleton variant="rounded" width={100} height={36} />
          </div>
        </div>
      ))}
    </div>
  );
}
