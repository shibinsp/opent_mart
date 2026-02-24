import { useState } from 'react';
import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';
import { 
  Star, 
  Clock, 
  MapPin, 
  Heart, 
  BadgeCheck,
  Store,
  Truck
} from 'lucide-react';
import { cn } from '@utils/cn';
import type { Vendor } from '@types';

interface VendorCardProps {
  vendor: Vendor;
  variant?: 'default' | 'compact' | 'featured';
  showFavorite?: boolean;
  onFavoriteToggle?: (vendorId: string, isFavorite: boolean) => void;
  isFavorite?: boolean;
  className?: string;
}

export function VendorCard({
  vendor,
  variant = 'default',
  showFavorite = true,
  onFavoriteToggle,
  isFavorite: initialFavorite = false,
  className,
}: VendorCardProps) {
  const [isFavorite, setIsFavorite] = useState(initialFavorite);
  const [imageLoaded, setImageLoaded] = useState(false);

  const handleFavoriteClick = (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    const newFavoriteState = !isFavorite;
    setIsFavorite(newFavoriteState);
    onFavoriteToggle?.(vendor.id, newFavoriteState);
  };

  const isOpen = () => {
    const now = new Date();
    const day = now.toLocaleDateString('en-US', { weekday: 'lowercase' });
    const hours = vendor.business_hours[day];
    if (!hours?.is_open) return false;
    
    const currentTime = now.getHours() * 60 + now.getMinutes();
    const [openHour, openMin] = (hours.open_time || '00:00').split(':').map(Number);
    const [closeHour, closeMin] = (hours.close_time || '23:59').split(':').map(Number);
    const openMinutes = openHour * 60 + openMin;
    const closeMinutes = closeHour * 60 + closeMin;
    
    return currentTime >= openMinutes && currentTime <= closeMinutes;
  };

  const openStatus = isOpen();

  // Calculate distance (mock - would come from geolocation in real app)
  const distance = '1.2 km';

  if (variant === 'compact') {
    return (
      <Link to={`/vendors/${vendor.slug}`}>
        <motion.div
          whileHover={{ y: -4 }}
          className={cn(
            'flex items-center gap-4 p-4 bg-white rounded-xl shadow-card hover:shadow-elevated transition-all',
            className
          )}
        >
          {/* Logo */}
          <div className="relative w-16 h-16 rounded-xl overflow-hidden flex-shrink-0">
            <img
              src={vendor.logo_url || '/placeholder-logo.jpg'}
              alt={vendor.business_name}
              className="w-full h-full object-cover"
            />
          </div>

          {/* Content */}
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2">
              <h3 className="font-semibold text-gray-900 truncate">
                {vendor.business_name}
              </h3>
              {vendor.is_verified && (
                <BadgeCheck className="w-4 h-4 text-primary-500 flex-shrink-0" />
              )}
            </div>
            
            <div className="flex items-center gap-3 mt-1 text-sm text-gray-500">
              <span className="flex items-center gap-1">
                <Star className="w-3.5 h-3.5 fill-warning-400 text-warning-400" />
                {vendor.rating.toFixed(1)}
              </span>
              <span>•</span>
              <span>{vendor.estimated_delivery_time}</span>
              <span>•</span>
              <span className={openStatus ? 'text-success-600' : 'text-gray-400'}>
                {openStatus ? 'Open' : 'Closed'}
              </span>
            </div>
          </div>
        </motion.div>
      </Link>
    );
  }

  if (variant === 'featured') {
    return (
      <Link to={`/vendors/${vendor.slug}`}>
        <motion.div
          whileHover={{ y: -8 }}
          className={cn(
            'group relative bg-white rounded-3xl shadow-card hover:shadow-elevated overflow-hidden transition-all',
            className
          )}
        >
          {/* Banner Image */}
          <div className="relative h-48 overflow-hidden">
            {!imageLoaded && (
              <div className="absolute inset-0 bg-gray-200 animate-pulse" />
            )}
            <img
              src={vendor.banner_url || '/placeholder-vendor.jpg'}
              alt={vendor.business_name}
              className={cn(
                'w-full h-full object-cover transition-all duration-500 group-hover:scale-105',
                !imageLoaded && 'opacity-0'
              )}
              onLoad={() => setImageLoaded(true)}
            />
            
            {/* Gradient Overlay */}
            <div className="absolute inset-0 bg-gradient-to-t from-black/70 via-black/20 to-transparent" />

            {/* Featured Badge */}
            <div className="absolute top-4 left-4">
              <span className="px-3 py-1.5 rounded-full text-xs font-semibold bg-secondary-500 text-white">
                Featured
              </span>
            </div>

            {/* Favorite Button */}
            {showFavorite && (
              <button
                onClick={handleFavoriteClick}
                className="absolute top-4 right-4 p-2.5 rounded-full bg-white/20 backdrop-blur-sm hover:bg-white/30 transition-colors"
                aria-label={isFavorite ? 'Remove from favorites' : 'Add to favorites'}
              >
                <Heart
                  className={cn(
                    'w-5 h-5 transition-colors',
                    isFavorite ? 'fill-danger-500 text-danger-500' : 'text-white'
                  )}
                />
              </button>
            )}

            {/* Logo & Info Overlay */}
            <div className="absolute bottom-0 left-0 right-0 p-4">
              <div className="flex items-end gap-3">
                <div className="w-16 h-16 rounded-xl bg-white p-1 shadow-lg">
                  <img
                    src={vendor.logo_url || '/placeholder-logo.jpg'}
                    alt=""
                    className="w-full h-full rounded-lg object-cover"
                  />
                </div>
                <div className="flex-1 pb-1">
                  <div className="flex items-center gap-2">
                    <h3 className="text-xl font-bold text-white">
                      {vendor.business_name}
                    </h3>
                    {vendor.is_verified && (
                      <BadgeCheck className="w-5 h-5 text-primary-400" />
                    )}
                  </div>
                  <p className="text-white/80 text-sm mt-0.5">
                    {vendor.categories.slice(0, 2).join(' • ')}
                  </p>
                </div>
              </div>
            </div>
          </div>

          {/* Content */}
          <div className="p-4">
            {/* Stats Row */}
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-4">
                {/* Rating */}
                <div className="flex items-center gap-1.5">
                  <div className="flex items-center gap-1 px-2 py-1 rounded-lg bg-warning-50">
                    <Star className="w-4 h-4 fill-warning-400 text-warning-400" />
                    <span className="font-semibold text-warning-700">{vendor.rating.toFixed(1)}</span>
                  </div>
                  <span className="text-sm text-gray-500">({vendor.review_count})</span>
                </div>

                {/* Delivery Time */}
                <div className="flex items-center gap-1 text-gray-600">
                  <Clock className="w-4 h-4" />
                  <span className="text-sm font-medium">{vendor.estimated_delivery_time}</span>
                </div>
              </div>

              {/* Status */}
              <span
                className={cn(
                  'px-2.5 py-1 rounded-full text-xs font-medium',
                  openStatus
                    ? 'bg-success-100 text-success-700'
                    : 'bg-gray-100 text-gray-600'
                )}
              >
                {openStatus ? 'Open Now' : 'Closed'}
              </span>
            </div>

            {/* Delivery Info */}
            <div className="flex items-center gap-4 mt-4 pt-4 border-t border-gray-100">
              <div className="flex items-center gap-1.5 text-sm text-gray-600">
                <Truck className="w-4 h-4 text-primary-500" />
                <span>
                  {vendor.delivery_fee === 0 
                    ? 'Free Delivery' 
                    : `Delivery ₹${vendor.delivery_fee}`}
                </span>
              </div>
              <div className="flex items-center gap-1.5 text-sm text-gray-600">
                <MapPin className="w-4 h-4 text-primary-500" />
                <span>{distance}</span>
              </div>
            </div>
          </div>
        </motion.div>
      </Link>
    );
  }

  // Default variant
  return (
    <Link to={`/vendors/${vendor.slug}`}>
      <motion.div
        whileHover={{ y: -4 }}
        className={cn(
          'group bg-white rounded-2xl shadow-card hover:shadow-elevated overflow-hidden transition-all',
          className
        )}
      >
        {/* Image Container */}
        <div className="relative h-44 overflow-hidden">
          {!imageLoaded && (
            <div className="absolute inset-0 bg-gray-200 animate-pulse" />
          )}
          <img
            src={vendor.banner_url || '/placeholder-vendor.jpg'}
            alt={vendor.business_name}
            className={cn(
              'w-full h-full object-cover transition-transform duration-500 group-hover:scale-105',
              !imageLoaded && 'opacity-0'
            )}
            onLoad={() => setImageLoaded(true)}
          />
          
          {/* Gradient Overlay */}
          <div className="absolute inset-0 bg-gradient-to-t from-black/50 to-transparent opacity-0 group-hover:opacity-100 transition-opacity" />

          {/* Status Badge */}
          <div className="absolute top-3 left-3">
            <span
              className={cn(
                'px-2.5 py-1 rounded-full text-xs font-medium',
                openStatus
                  ? 'bg-success-500 text-white'
                  : 'bg-gray-500 text-white'
              )}
            >
              {openStatus ? 'Open' : 'Closed'}
            </span>
          </div>

          {/* Featured Badge */}
          {vendor.is_featured && (
            <div className="absolute top-3 right-3">
              <span className="px-2.5 py-1 rounded-full text-xs font-medium bg-secondary-500 text-white">
                Featured
              </span>
            </div>
          )}

          {/* Favorite Button */}
          {showFavorite && (
            <button
              onClick={handleFavoriteClick}
              className="absolute bottom-3 right-3 p-2 rounded-full bg-white/90 hover:bg-white shadow-md opacity-0 group-hover:opacity-100 transition-all transform translate-y-2 group-hover:translate-y-0"
              aria-label={isFavorite ? 'Remove from favorites' : 'Add to favorites'}
            >
              <Heart
                className={cn(
                  'w-4 h-4 transition-colors',
                  isFavorite ? 'fill-danger-500 text-danger-500' : 'text-gray-600'
                )}
              />
            </button>
          )}

          {/* Logo */}
          <div className="absolute -bottom-6 left-4">
            <div className="w-14 h-14 rounded-xl bg-white shadow-lg p-1">
              <img
                src={vendor.logo_url || '/placeholder-logo.jpg'}
                alt=""
                className="w-full h-full rounded-lg object-cover"
              />
            </div>
          </div>
        </div>

        {/* Content */}
        <div className="pt-8 pb-4 px-4">
          {/* Title Row */}
          <div className="flex items-start justify-between">
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2">
                <h3 className="font-semibold text-gray-900 group-hover:text-primary-600 transition-colors truncate">
                  {vendor.business_name}
                </h3>
                {vendor.is_verified && (
                  <BadgeCheck className="w-4 h-4 text-primary-500 flex-shrink-0" />
                )}
              </div>
              
              {/* Categories */}
              <p className="text-sm text-gray-500 mt-0.5 truncate">
                {vendor.categories.slice(0, 3).join(' • ')}
              </p>
            </div>
          </div>

          {/* Rating & Delivery */}
          <div className="flex items-center gap-4 mt-3">
            {/* Rating */}
            <div className="flex items-center gap-1">
              <Star className="w-4 h-4 fill-warning-400 text-warning-400" />
              <span className="text-sm font-medium text-gray-900">
                {vendor.rating.toFixed(1)}
              </span>
              <span className="text-sm text-gray-500">
                ({vendor.review_count})
              </span>
            </div>

            {/* Delivery Time */}
            <div className="flex items-center gap-1 text-gray-500">
              <Clock className="w-4 h-4" />
              <span className="text-sm">{vendor.estimated_delivery_time}</span>
            </div>

            {/* Distance */}
            <div className="flex items-center gap-1 text-gray-500">
              <MapPin className="w-4 h-4" />
              <span className="text-sm">{distance}</span>
            </div>
          </div>

          {/* Delivery Info */}
          <div className="mt-3 pt-3 border-t border-gray-100 flex items-center justify-between">
            <div className="flex items-center gap-1 text-sm text-gray-600">
              <Store className="w-4 h-4 text-primary-500" />
              <span>
                {vendor.delivery_fee === 0 ? 'Free Delivery' : `₹${vendor.delivery_fee} delivery`}
              </span>
            </div>
            <span className="text-sm text-gray-500">
              Min ₹{vendor.minimum_order_amount}
            </span>
          </div>
        </div>
      </motion.div>
    </Link>
  );
}
