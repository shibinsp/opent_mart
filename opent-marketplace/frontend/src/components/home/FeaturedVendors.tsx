import { useRef, useCallback, useState, useEffect } from 'react';
import { motion, useInView } from 'framer-motion';
import { ChevronLeft, ChevronRight, Star, Clock, ArrowRight, MapPin, BadgeCheck } from 'lucide-react';
import { Link } from 'react-router-dom';
import type { Vendor } from '@types';
import { cn } from '@utils/cn';

interface FeaturedVendorsProps {
  vendors: Vendor[];
  title?: string;
  subtitle?: string;
  showViewAll?: boolean;
  viewAllLink?: string;
}

export function FeaturedVendors({ 
  vendors, 
  title = 'Featured Vendors',
  subtitle = 'Top-rated shops in your neighborhood',
  showViewAll = true,
  viewAllLink = '/vendors',
}: FeaturedVendorsProps) {
  const scrollContainerRef = useRef<HTMLDivElement>(null);
  const sectionRef = useRef<HTMLElement>(null);
  const isInView = useInView(sectionRef, { once: true, margin: '-100px' });
  const [canScrollLeft, setCanScrollLeft] = useState(false);
  const [canScrollRight, setCanScrollRight] = useState(true);

  const checkScrollability = useCallback(() => {
    if (scrollContainerRef.current) {
      const { scrollLeft, scrollWidth, clientWidth } = scrollContainerRef.current;
      setCanScrollLeft(scrollLeft > 0);
      setCanScrollRight(scrollLeft < scrollWidth - clientWidth - 10);
    }
  }, []);

  useEffect(() => {
    const container = scrollContainerRef.current;
    if (container) {
      container.addEventListener('scroll', checkScrollability);
      checkScrollability();
      return () => container.removeEventListener('scroll', checkScrollability);
    }
  }, [checkScrollability]);

  const scroll = useCallback((direction: 'left' | 'right') => {
    if (scrollContainerRef.current) {
      const scrollAmount = 340;
      scrollContainerRef.current.scrollBy({
        left: direction === 'left' ? -scrollAmount : scrollAmount,
        behavior: 'smooth',
      });
    }
  }, []);

  const isOpen = useCallback((vendor: Vendor) => {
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
  }, []);

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1,
        delayChildren: 0.2,
      },
    },
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 30 },
    visible: {
      opacity: 1,
      y: 0,
      transition: {
        duration: 0.5,
        ease: [0.25, 0.46, 0.45, 0.94],
      },
    },
  };

  if (vendors.length === 0) {
    return null;
  }

  return (
    <section ref={sectionRef} className="py-16 lg:py-20 bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <motion.div 
          className="flex flex-col sm:flex-row sm:items-end justify-between mb-8 gap-4"
          initial={{ opacity: 0, y: 20 }}
          animate={isInView ? { opacity: 1, y: 0 } : {}}
          transition={{ duration: 0.5 }}
        >
          <div>
            <h2 className="text-3xl font-bold text-gray-900">
              {title}
            </h2>
            <p className="mt-2 text-gray-600">
              {subtitle}
            </p>
          </div>
          
          <div className="flex items-center gap-3">
            {/* Navigation Arrows */}
            <div className="flex items-center gap-2">
              <motion.button
                onClick={() => scroll('left')}
                whileHover={{ scale: canScrollLeft ? 1.1 : 1 }}
                whileTap={{ scale: canScrollLeft ? 0.9 : 1 }}
                disabled={!canScrollLeft}
                className={cn(
                  'p-2.5 rounded-full shadow-md transition-all',
                  canScrollLeft
                    ? 'bg-white text-gray-700 hover:text-primary-600 hover:shadow-lg'
                    : 'bg-gray-100 text-gray-400 cursor-not-allowed'
                )}
                aria-label="Scroll left"
              >
                <ChevronLeft className="w-5 h-5" />
              </motion.button>
              <motion.button
                onClick={() => scroll('right')}
                whileHover={{ scale: canScrollRight ? 1.1 : 1 }}
                whileTap={{ scale: canScrollRight ? 0.9 : 1 }}
                disabled={!canScrollRight}
                className={cn(
                  'p-2.5 rounded-full shadow-md transition-all',
                  canScrollRight
                    ? 'bg-white text-gray-700 hover:text-primary-600 hover:shadow-lg'
                    : 'bg-gray-100 text-gray-400 cursor-not-allowed'
                )}
                aria-label="Scroll right"
              >
                <ChevronRight className="w-5 h-5" />
              </motion.button>
            </div>
            
            {/* View All Link */}
            {showViewAll && (
              <Link
                to={viewAllLink}
                className="hidden sm:flex items-center gap-1 text-primary-600 hover:text-primary-700 font-medium ml-4 group"
              >
                View All
                <ArrowRight className="w-4 h-4 transition-transform group-hover:translate-x-1" />
              </Link>
            )}
          </div>
        </motion.div>

        {/* Vendors Scroll Container */}
        <motion.div
          ref={scrollContainerRef}
          variants={containerVariants}
          initial="hidden"
          animate={isInView ? 'visible' : 'hidden'}
          className="flex gap-6 overflow-x-auto scrollbar-hide pb-4 -mx-4 px-4 snap-x snap-mandatory"
          style={{ scrollbarWidth: 'none', msOverflowStyle: 'none' }}
        >
          {vendors.map((vendor, index) => {
            const openStatus = isOpen(vendor);
            return (
              <motion.div
                key={vendor.id}
                variants={itemVariants}
                className="flex-shrink-0 w-80 snap-start"
              >
                <Link to={`/vendors/${vendor.slug}`}>
                  <motion.div
                    whileHover={{ y: -8 }}
                    transition={{ duration: 0.3 }}
                    className="group bg-white rounded-2xl shadow-card hover:shadow-elevated transition-all duration-300 overflow-hidden h-full"
                  >
                    {/* Image Container */}
                    <div className="relative h-44 overflow-hidden">
                      <motion.img
                        src={vendor.banner_url || '/placeholder-vendor.jpg'}
                        alt={vendor.business_name}
                        className="w-full h-full object-cover"
                        whileHover={{ scale: 1.1 }}
                        transition={{ duration: 0.6 }}
                      />
                      
                      {/* Gradient Overlay */}
                      <div className="absolute inset-0 bg-gradient-to-t from-black/60 via-transparent to-transparent" />
                      
                      {/* Status Badge */}
                      <motion.div 
                        className="absolute top-3 left-3"
                        initial={{ opacity: 0, x: -20 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: index * 0.1 + 0.3 }}
                      >
                        <span
                          className={cn(
                            'px-3 py-1.5 rounded-full text-xs font-semibold shadow-lg',
                            openStatus
                              ? 'bg-success-500 text-white'
                              : 'bg-gray-500 text-white'
                          )}
                        >
                          {openStatus ? 'Open Now' : 'Closed'}
                        </span>
                      </motion.div>

                      {/* Featured Badge */}
                      {vendor.is_featured && (
                        <motion.div 
                          className="absolute top-3 right-3"
                          initial={{ opacity: 0, x: 20 }}
                          animate={{ opacity: 1, x: 0 }}
                          transition={{ delay: index * 0.1 + 0.3 }}
                        >
                          <span className="px-3 py-1.5 rounded-full text-xs font-semibold bg-secondary-500 text-white shadow-lg">
                            Featured
                          </span>
                        </motion.div>
                      )}

                      {/* Verified Badge */}
                      {vendor.is_verified && (
                        <motion.div
                          className="absolute bottom-3 right-3"
                          initial={{ opacity: 0, scale: 0 }}
                          animate={{ opacity: 1, scale: 1 }}
                          transition={{ delay: index * 0.1 + 0.4 }}
                        >
                          <div className="p-1.5 bg-white rounded-full shadow-lg">
                            <BadgeCheck className="w-4 h-4 text-primary-500" />
                          </div>
                        </motion.div>
                      )}

                      {/* Logo */}
                      <motion.div 
                        className="absolute -bottom-6 left-4"
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ delay: index * 0.1 + 0.2 }}
                      >
                        <div className="w-16 h-16 rounded-xl bg-white shadow-lg p-1">
                          <img
                            src={vendor.logo_url || '/placeholder-logo.jpg'}
                            alt=""
                            className="w-full h-full rounded-lg object-cover"
                          />
                        </div>
                      </motion.div>
                    </div>

                    {/* Content */}
                    <div className="pt-8 pb-5 px-5">
                      <h3 className="font-semibold text-gray-900 group-hover:text-primary-600 transition-colors truncate text-lg">
                        {vendor.business_name}
                      </h3>
                      
                      {/* Categories */}
                      <p className="text-sm text-gray-500 mt-1 truncate">
                        {vendor.categories.slice(0, 3).join(' • ')}
                      </p>

                      {/* Rating & Delivery */}
                      <div className="flex items-center gap-4 mt-4">
                        {/* Rating */}
                        <div className="flex items-center gap-1.5">
                          <div className="flex items-center gap-1 px-2 py-1 rounded-lg bg-warning-50">
                            <Star className="w-4 h-4 fill-warning-400 text-warning-400" />
                            <span className="font-semibold text-warning-700">
                              {vendor.rating.toFixed(1)}
                            </span>
                          </div>
                          <span className="text-sm text-gray-500">
                            ({vendor.review_count})
                          </span>
                        </div>

                        {/* Delivery Time */}
                        <div className="flex items-center gap-1 text-gray-600">
                          <Clock className="w-4 h-4 text-primary-500" />
                          <span className="text-sm font-medium">{vendor.estimated_delivery_time}</span>
                        </div>
                      </div>

                      {/* Delivery Info */}
                      <div className="mt-4 pt-4 border-t border-gray-100 flex items-center justify-between">
                        <div className="flex items-center gap-1.5 text-sm text-gray-600">
                          <MapPin className="w-4 h-4 text-primary-500" />
                          <span>
                            {vendor.delivery_fee === 0 
                              ? 'Free Delivery' 
                              : `₹${vendor.delivery_fee}`}
                          </span>
                        </div>
                        <span className="text-sm text-gray-500">
                          Min ₹{vendor.minimum_order_amount}
                        </span>
                      </div>
                    </div>
                  </motion.div>
                </Link>
              </motion.div>
            );
          })}
        </motion.div>

        {/* Mobile View All Link */}
        {showViewAll && (
          <motion.div 
            className="mt-6 text-center sm:hidden"
            initial={{ opacity: 0 }}
            animate={isInView ? { opacity: 1 } : {}}
            transition={{ delay: 0.5 }}
          >
            <Link
              to={viewAllLink}
              className="inline-flex items-center gap-1 text-primary-600 hover:text-primary-700 font-medium"
            >
              View All Vendors
              <ArrowRight className="w-4 h-4" />
            </Link>
          </motion.div>
        )}
      </div>
    </section>
  );
}
