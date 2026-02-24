import { useState, useEffect, useRef, useCallback } from 'react';
import { motion, AnimatePresence, useScroll, useTransform } from 'framer-motion';
import { 
  Search, 
  MapPin, 
  ChevronLeft, 
  ChevronRight,
  ShoppingBag,
  Store,
  Clock,
  Sparkles,
  ArrowRight,
  Loader2
} from 'lucide-react';
import { Button } from '@components/common/Button';
import { cn } from '@utils/cn';

interface Category {
  id: string;
  name: string;
  icon: React.ReactNode;
  color: string;
  description: string;
}

const categories: Category[] = [
  { 
    id: '1', 
    name: 'Groceries', 
    icon: <ShoppingBag className="w-6 h-6" />, 
    color: 'bg-green-500',
    description: 'Fresh produce & essentials'
  },
  { 
    id: '2', 
    name: 'Restaurants', 
    icon: <Store className="w-6 h-6" />, 
    color: 'bg-orange-500',
    description: 'Delicious food near you'
  },
  { 
    id: '3', 
    name: 'Pharmacy', 
    icon: <Clock className="w-6 h-6" />, 
    color: 'bg-blue-500',
    description: 'Medicines & healthcare'
  },
  { 
    id: '4', 
    name: 'Bakery', 
    icon: <Sparkles className="w-6 h-6" />, 
    color: 'bg-pink-500',
    description: 'Fresh breads & pastries'
  },
  { 
    id: '5', 
    name: 'Flowers', 
    icon: <ShoppingBag className="w-6 h-6" />, 
    color: 'bg-purple-500',
    description: 'Beautiful arrangements'
  },
  { 
    id: '6', 
    name: 'Pet Supplies', 
    icon: <Store className="w-6 h-6" />, 
    color: 'bg-yellow-500',
    description: 'Everything for pets'
  },
];

interface HeroSectionProps {
  onSearch?: (query: string, location: string) => void;
  onLocationClick?: () => void;
  userLocation?: string;
  isLocating?: boolean;
  featuredCategories?: Category[];
}

export function HeroSection({ 
  onSearch, 
  onLocationClick, 
  userLocation = 'Detecting location...',
  isLocating = false,
  featuredCategories = categories,
}: HeroSectionProps) {
  const [searchQuery, setSearchQuery] = useState('');
  const [currentCategoryIndex, setCurrentCategoryIndex] = useState(0);
  const [isAutoPlaying, setIsAutoPlaying] = useState(true);
  const [isSearchFocused, setIsSearchFocused] = useState(false);
  const carouselRef = useRef<HTMLDivElement>(null);
  const sectionRef = useRef<HTMLElement>(null);
  
  // Parallax scroll effect
  const { scrollYProgress } = useScroll({
    target: sectionRef,
    offset: ['start start', 'end start'],
  });
  
  const backgroundY = useTransform(scrollYProgress, [0, 1], ['0%', '30%']);
  const opacity = useTransform(scrollYProgress, [0, 0.5], [1, 0]);

  // Auto-rotate categories
  useEffect(() => {
    if (!isAutoPlaying) return;
    
    const interval = setInterval(() => {
      setCurrentCategoryIndex((prev) => (prev + 1) % featuredCategories.length);
    }, 4000);

    return () => clearInterval(interval);
  }, [isAutoPlaying, featuredCategories.length]);

  const handleSearch = useCallback((e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      onSearch?.(searchQuery, userLocation);
    }
  }, [searchQuery, userLocation, onSearch]);

  const scrollCategories = useCallback((direction: 'left' | 'right') => {
    setIsAutoPlaying(false);
    if (direction === 'left') {
      setCurrentCategoryIndex((prev) => 
        (prev - 1 + featuredCategories.length) % featuredCategories.length
      );
    } else {
      setCurrentCategoryIndex((prev) => (prev + 1) % featuredCategories.length);
    }
  }, [featuredCategories.length]);

  const handleCategoryClick = useCallback((index: number) => {
    setCurrentCategoryIndex(index);
    setIsAutoPlaying(false);
  }, []);

  // Get visible categories for carousel (3 at a time)
  const getVisibleCategories = useCallback(() => {
    const prev = (currentCategoryIndex - 1 + featuredCategories.length) % featuredCategories.length;
    const next = (currentCategoryIndex + 1) % featuredCategories.length;
    return [
      { ...featuredCategories[prev], position: 'prev' as const },
      { ...featuredCategories[currentCategoryIndex], position: 'current' as const },
      { ...featuredCategories[next], position: 'next' as const },
    ];
  }, [currentCategoryIndex, featuredCategories]);

  const visibleCategories = getVisibleCategories();

  // Animation variants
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
        duration: 0.6,
        ease: [0.25, 0.46, 0.45, 0.94],
      },
    },
  };

  const floatingAnimation = {
    y: [0, -10, 0],
    transition: {
      duration: 3,
      repeat: Infinity,
      ease: 'easeInOut',
    },
  };

  return (
    <section 
      ref={sectionRef}
      className="relative min-h-[600px] lg:min-h-[700px] flex items-center justify-center overflow-hidden"
    >
      {/* Animated Gradient Background */}
      <motion.div 
        className="absolute inset-0 bg-gradient-to-br from-primary-600 via-primary-700 to-secondary-700"
        style={{ y: backgroundY }}
      >
        {/* Animated Orbs */}
        <motion.div
          className="absolute top-20 left-10 w-72 h-72 bg-white/10 rounded-full blur-3xl"
          animate={{
            x: [0, 50, 0],
            y: [0, 30, 0],
            scale: [1, 1.2, 1],
          }}
          transition={{
            duration: 8,
            repeat: Infinity,
            ease: 'easeInOut',
          }}
        />
        <motion.div
          className="absolute bottom-20 right-10 w-96 h-96 bg-secondary-500/20 rounded-full blur-3xl"
          animate={{
            x: [0, -30, 0],
            y: [0, -50, 0],
            scale: [1, 1.3, 1],
          }}
          transition={{
            duration: 10,
            repeat: Infinity,
            ease: 'easeInOut',
          }}
        />
        <motion.div
          className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-primary-400/10 rounded-full blur-3xl"
          animate={{
            scale: [1, 1.1, 1],
            rotate: [0, 180, 360],
          }}
          transition={{
            duration: 20,
            repeat: Infinity,
            ease: 'linear',
          }}
        />
        
        {/* Grid Pattern Overlay */}
        <div 
          className="absolute inset-0 opacity-[0.03]"
          style={{
            backgroundImage: `url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='1'%3E%3Cpath d='M36 34v-4h-2v4h-4v2h4v4h2v-4h4v-2h-4zm0-30V0h-2v4h-4v2h4v4h2V6h4V4h-4zM6 34v-4H4v4H0v2h4v4h2v-4h4v-2H6zM6 4V0H4v4H0v2h4v4h2V6h4V4H6z'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E")`,
          }}
        />
      </motion.div>

      {/* Content */}
      <motion.div 
        className="relative z-10 w-full max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-16"
        style={{ opacity }}
        variants={containerVariants}
        initial="hidden"
        animate="visible"
      >
        <div className="text-center mb-12">
          {/* Badge */}
          <motion.div
            variants={itemVariants}
            className="inline-flex items-center gap-2 px-4 py-2 bg-white/10 backdrop-blur-sm rounded-full text-white/90 text-sm font-medium mb-6 border border-white/10"
          >
            <motion.span
              animate={{ rotate: [0, 15, -15, 0] }}
              transition={{ duration: 2, repeat: Infinity, repeatDelay: 3 }}
            >
              <Sparkles className="w-4 h-4" />
            </motion.span>
            <span>Discover Local. Shop Fresh.</span>
          </motion.div>

          {/* Headline */}
          <motion.h1
            variants={itemVariants}
            className="text-4xl sm:text-5xl lg:text-6xl font-bold text-white mb-6 leading-tight"
          >
            Everything you need,
            <br />
            <span className="text-secondary-300">delivered in minutes</span>
          </motion.h1>

          {/* Subheadline */}
          <motion.p
            variants={itemVariants}
            className="text-lg sm:text-xl text-white/80 max-w-2xl mx-auto mb-8"
          >
            Connect with local vendors in your neighborhood. Fresh groceries, 
            delicious food, daily essentials — all from shops near you.
          </motion.p>
        </div>

        {/* Search Bar */}
        <motion.div
          variants={itemVariants}
          className="max-w-3xl mx-auto mb-12"
        >
          <form onSubmit={handleSearch} className="relative">
            <motion.div 
              className={cn(
                'flex flex-col sm:flex-row gap-3 bg-white rounded-2xl p-2 shadow-2xl transition-all duration-300',
                isSearchFocused && 'ring-4 ring-white/20'
              )}
              animate={floatingAnimation}
            >
              {/* Location Button */}
              <motion.button
                type="button"
                onClick={onLocationClick}
                whileHover={{ scale: 1.02 }}
                whileTap={{ scale: 0.98 }}
                className="flex items-center gap-2 px-4 py-3 text-gray-700 hover:bg-gray-50 rounded-xl transition-colors"
                disabled={isLocating}
              >
                {isLocating ? (
                  <Loader2 className="w-5 h-5 text-primary-600 animate-spin" />
                ) : (
                  <MapPin className="w-5 h-5 text-primary-600" />
                )}
                <span className="text-sm font-medium truncate max-w-[150px]">
                  {userLocation}
                </span>
              </motion.button>

              <div className="hidden sm:block w-px bg-gray-200 self-center h-8" />

              {/* Search Input */}
              <div className="flex-1 relative">
                <Search className="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
                <input
                  type="text"
                  placeholder="Search for products, vendors, or categories..."
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  onFocus={() => setIsSearchFocused(true)}
                  onBlur={() => setIsSearchFocused(false)}
                  className="w-full pl-12 pr-4 py-3 text-gray-900 placeholder-gray-400 bg-transparent focus:outline-none"
                  aria-label="Search products, vendors, or categories"
                />
              </div>

              {/* Search Button */}
              <Button
                type="submit"
                size="lg"
                className="rounded-xl px-8"
                rightIcon={<ArrowRight className="w-5 h-5" />}
              >
                Search
              </Button>
            </motion.div>
          </form>
        </motion.div>

        {/* Categories Carousel */}
        <motion.div
          variants={itemVariants}
          className="relative max-w-2xl mx-auto"
        >
          <p className="text-white/60 text-sm text-center mb-4">Popular Categories</p>
          
          <div className="flex items-center justify-center gap-4">
            {/* Left Arrow */}
            <motion.button
              onClick={() => scrollCategories('left')}
              whileHover={{ scale: 1.1 }}
              whileTap={{ scale: 0.9 }}
              className="p-2 rounded-full bg-white/10 hover:bg-white/20 text-white transition-colors backdrop-blur-sm"
              aria-label="Previous category"
            >
              <ChevronLeft className="w-5 h-5" />
            </motion.button>

            {/* Categories */}
            <div 
              ref={carouselRef}
              className="flex gap-4 overflow-hidden"
              onMouseEnter={() => setIsAutoPlaying(false)}
              onMouseLeave={() => setIsAutoPlaying(true)}
            >
              <AnimatePresence mode="popLayout">
                {visibleCategories.map((category, index) => (
                  <motion.button
                    key={category.id}
                    layout
                    initial={{ opacity: 0, scale: 0.8, rotateY: -30 }}
                    animate={{ 
                      opacity: category.position === 'current' ? 1 : 0.5, 
                      scale: category.position === 'current' ? 1 : 0.9,
                      rotateY: category.position === 'prev' ? -15 : category.position === 'next' ? 15 : 0,
                    }}
                    exit={{ opacity: 0, scale: 0.8, rotateY: 30 }}
                    transition={{ duration: 0.4, ease: 'easeOut' }}
                    onClick={() => handleCategoryClick(
                      featuredCategories.findIndex(c => c.id === category.id)
                    )}
                    className={cn(
                      'flex flex-col items-center gap-2 p-4 rounded-2xl transition-all backdrop-blur-sm',
                      category.position === 'current'
                        ? 'bg-white text-gray-900 shadow-xl scale-105' 
                        : 'bg-white/10 text-white hover:bg-white/20'
                    )}
                    whileHover={{ scale: category.position === 'current' ? 1.05 : 1.02 }}
                    whileTap={{ scale: 0.95 }}
                  >
                    <div className={cn(
                      'p-3 rounded-xl transition-colors',
                      category.position === 'current' 
                        ? `${category.color} text-white shadow-lg` 
                        : 'bg-white/20'
                    )}>
                      {category.icon}
                    </div>
                    <span className="text-sm font-medium whitespace-nowrap">
                      {category.name}
                    </span>
                    {category.position === 'current' && (
                      <motion.span 
                        initial={{ opacity: 0, height: 0 }}
                        animate={{ opacity: 1, height: 'auto' }}
                        className="text-xs text-gray-500"
                      >
                        {category.description}
                      </motion.span>
                    )}
                  </motion.button>
                ))}
              </AnimatePresence>
            </div>

            {/* Right Arrow */}
            <motion.button
              onClick={() => scrollCategories('right')}
              whileHover={{ scale: 1.1 }}
              whileTap={{ scale: 0.9 }}
              className="p-2 rounded-full bg-white/10 hover:bg-white/20 text-white transition-colors backdrop-blur-sm"
              aria-label="Next category"
            >
              <ChevronRight className="w-5 h-5" />
            </motion.button>
          </div>

          {/* Carousel Indicators */}
          <div className="flex justify-center gap-2 mt-6">
            {featuredCategories.map((_, index) => (
              <button
                key={index}
                onClick={() => handleCategoryClick(index)}
                className={cn(
                  'h-1.5 rounded-full transition-all duration-300',
                  index === currentCategoryIndex 
                    ? 'w-6 bg-white' 
                    : 'w-1.5 bg-white/30 hover:bg-white/50'
                )}
                aria-label={`Go to category ${index + 1}`}
              />
            ))}
          </div>
        </motion.div>

        {/* CTA Buttons */}
        <motion.div
          variants={itemVariants}
          className="flex flex-col sm:flex-row items-center justify-center gap-4 mt-12"
        >
          <motion.div
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <Button
              variant="secondary"
              size="lg"
              className="rounded-full px-8 shadow-lg"
              rightIcon={<ShoppingBag className="w-5 h-5" />}
            >
              Start Shopping
            </Button>
          </motion.div>
          <motion.div
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            <Button
              variant="outline"
              size="lg"
              className="rounded-full px-8 border-white/30 text-white hover:bg-white/10 backdrop-blur-sm"
            >
              Become a Vendor
            </Button>
          </motion.div>
        </motion.div>

        {/* Stats */}
        <motion.div
          variants={itemVariants}
          className="flex flex-wrap items-center justify-center gap-8 mt-16 pt-8 border-t border-white/10"
        >
          {[
            { value: '10K+', label: 'Local Vendors' },
            { value: '50K+', label: 'Products' },
            { value: '30min', label: 'Avg. Delivery' },
            { value: '4.9', label: 'App Rating' },
          ].map((stat, index) => (
            <motion.div
              key={stat.label}
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: 0.8 + index * 0.1 }}
              className="text-center"
            >
              <div className="text-2xl sm:text-3xl font-bold text-white">
                {stat.value}
              </div>
              <div className="text-sm text-white/60">{stat.label}</div>
            </motion.div>
          ))}
        </motion.div>
      </motion.div>

      {/* Bottom Gradient Fade */}
      <div className="absolute bottom-0 left-0 right-0 h-32 bg-gradient-to-t from-gray-50 to-transparent" />
    </section>
  );
}
