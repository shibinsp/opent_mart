import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Link } from 'react-router-dom';
import { 
  Plus, 
  Minus, 
  Eye, 
  Heart,
  Check,
  AlertCircle
} from 'lucide-react';
import { cn } from '@utils/cn';
import { Button } from '@components/common/Button';
import type { Product } from '@types';

interface ProductCardProps {
  product: Product;
  variant?: 'default' | 'compact' | 'horizontal';
  showQuickView?: boolean;
  onAddToCart?: (product: Product, quantity: number) => void;
  onQuickView?: (product: Product) => void;
  className?: string;
}

export function ProductCard({
  product,
  variant = 'default',
  showQuickView = true,
  onAddToCart,
  onQuickView,
  className,
}: ProductCardProps) {
  const [quantity, setQuantity] = useState(0);
  const [isHovered, setIsHovered] = useState(false);
  const [imageLoaded, setImageLoaded] = useState(false);
  const [isFavorite, setIsFavorite] = useState(false);

  const primaryImage = product.images.find(img => img.is_primary) || product.images[0];
  const discountPercentage = product.sale_price
    ? Math.round(((product.base_price - product.sale_price) / product.base_price) * 100)
    : 0;

  const isLowStock = product.quantity_available > 0 && product.quantity_available <= 5;
  const isOutOfStock = product.quantity_available === 0 || product.status === 'out_of_stock';

  const handleAddToCart = () => {
    if (isOutOfStock) return;
    const newQuantity = quantity + 1;
    setQuantity(newQuantity);
    onAddToCart?.(product, newQuantity);
  };

  const handleUpdateQuantity = (delta: number) => {
    const newQuantity = Math.max(0, quantity + delta);
    setQuantity(newQuantity);
    if (newQuantity > 0) {
      onAddToCart?.(product, newQuantity);
    }
  };

  const handleQuickView = (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    onQuickView?.(product);
  };

  const handleFavoriteClick = (e: React.MouseEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsFavorite(!isFavorite);
  };

  // Format price
  const formatPrice = (price: number) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0,
    }).format(price);
  };

  if (variant === 'horizontal') {
    return (
      <Link to={`/products/${product.slug}`}>
        <motion.div
          whileHover={{ x: 4 }}
          className={cn(
            'flex gap-4 p-4 bg-white rounded-xl shadow-card hover:shadow-elevated transition-all',
            isOutOfStock && 'opacity-75',
            className
          )}
        >
          {/* Image */}
          <div className="relative w-24 h-24 rounded-lg overflow-hidden flex-shrink-0">
            {!imageLoaded && <div className="absolute inset-0 bg-gray-200 animate-pulse" />}
            <img
              src={primaryImage?.url || '/placeholder-product.jpg'}
              alt={product.name}
              className={cn(
                'w-full h-full object-cover',
                !imageLoaded && 'opacity-0'
              )}
              onLoad={() => setImageLoaded(true)}
            />
            {discountPercentage > 0 && (
              <div className="absolute top-1 left-1 px-1.5 py-0.5 bg-danger-500 text-white text-xs font-bold rounded">
                -{discountPercentage}%
              </div>
            )}
          </div>

          {/* Content */}
          <div className="flex-1 min-w-0">
            <h3 className="font-medium text-gray-900 line-clamp-2">
              {product.name}
            </h3>
            
            {product.short_description && (
              <p className="text-sm text-gray-500 mt-1 line-clamp-1">
                {product.short_description}
              </p>
            )}

            {/* Price */}
            <div className="flex items-center gap-2 mt-2">
              <span className="font-bold text-gray-900">
                {formatPrice(product.sale_price || product.base_price)}
              </span>
              {product.sale_price && (
                <span className="text-sm text-gray-400 line-through">
                  {formatPrice(product.base_price)}
                </span>
              )}
            </div>

            {/* Stock Status */}
            {isOutOfStock ? (
              <span className="inline-flex items-center gap-1 text-xs text-danger-600 mt-1">
                <AlertCircle className="w-3 h-3" />
                Out of Stock
              </span>
            ) : isLowStock && (
              <span className="text-xs text-warning-600 mt-1">
                Only {product.quantity_available} left
              </span>
            )}
          </div>

          {/* Add Button */}
          <div className="flex items-center">
            {quantity === 0 ? (
              <Button
                size="sm"
                onClick={(e) => {
                  e.preventDefault();
                  handleAddToCart();
                }}
                disabled={isOutOfStock}
              >
                <Plus className="w-4 h-4" />
              </Button>
            ) : (
              <div className="flex items-center gap-2 bg-primary-50 rounded-lg p-1">
                <button
                  onClick={(e) => {
                    e.preventDefault();
                    handleUpdateQuantity(-1);
                  }}
                  className="p-1.5 rounded-md hover:bg-white transition-colors"
                >
                  <Minus className="w-4 h-4 text-primary-600" />
                </button>
                <span className="w-6 text-center font-medium text-primary-700">
                  {quantity}
                </span>
                <button
                  onClick={(e) => {
                    e.preventDefault();
                    handleUpdateQuantity(1);
                  }}
                  className="p-1.5 rounded-md hover:bg-white transition-colors"
                >
                  <Plus className="w-4 h-4 text-primary-600" />
                </button>
              </div>
            )}
          </div>
        </motion.div>
      </Link>
    );
  }

  if (variant === 'compact') {
    return (
      <Link to={`/products/${product.slug}`}>
        <motion.div
          whileHover={{ y: -4 }}
          className={cn(
            'group bg-white rounded-xl shadow-card hover:shadow-elevated overflow-hidden transition-all',
            isOutOfStock && 'opacity-75',
            className
          )}
        >
          {/* Image */}
          <div className="relative aspect-square overflow-hidden">
            {!imageLoaded && <div className="absolute inset-0 bg-gray-200 animate-pulse" />}
            <img
              src={primaryImage?.url || '/placeholder-product.jpg'}
              alt={product.name}
              className={cn(
                'w-full h-full object-cover transition-transform duration-500 group-hover:scale-110',
                !imageLoaded && 'opacity-0'
              )}
              onLoad={() => setImageLoaded(true)}
            />
            
            {/* Discount Badge */}
            {discountPercentage > 0 && (
              <div className="absolute top-2 left-2 px-2 py-1 bg-danger-500 text-white text-xs font-bold rounded-lg">
                {discountPercentage}% OFF
              </div>
            )}

            {/* Quick Actions */}
            <div className="absolute top-2 right-2 flex flex-col gap-2 opacity-0 group-hover:opacity-100 transition-opacity">
              <button
                onClick={handleFavoriteClick}
                className="p-2 rounded-full bg-white/90 hover:bg-white shadow-md transition-colors"
              >
                <Heart
                  className={cn(
                    'w-4 h-4',
                    isFavorite ? 'fill-danger-500 text-danger-500' : 'text-gray-600'
                  )}
                />
              </button>
            </div>

            {/* Stock Overlay */}
            {isOutOfStock && (
              <div className="absolute inset-0 bg-black/50 flex items-center justify-center">
                <span className="px-3 py-1 bg-white text-gray-900 text-sm font-medium rounded-lg">
                  Out of Stock
                </span>
              </div>
            )}
          </div>

          {/* Content */}
          <div className="p-3">
            <h3 className="font-medium text-gray-900 text-sm line-clamp-2 group-hover:text-primary-600 transition-colors">
              {product.name}
            </h3>
            
            <div className="flex items-center justify-between mt-2">
              <div className="flex items-center gap-1.5">
                <span className="font-bold text-gray-900 text-sm">
                  {formatPrice(product.sale_price || product.base_price)}
                </span>
                {product.sale_price && (
                  <span className="text-xs text-gray-400 line-through">
                    {formatPrice(product.base_price)}
                  </span>
                )}
              </div>

              {/* Add Button */}
              {quantity === 0 ? (
                <button
                  onClick={(e) => {
                    e.preventDefault();
                    handleAddToCart();
                  }}
                  disabled={isOutOfStock}
                  className="p-1.5 rounded-lg bg-primary-100 text-primary-600 hover:bg-primary-200 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                >
                  <Plus className="w-4 h-4" />
                </button>
              ) : (
                <div className="flex items-center gap-1 bg-primary-50 rounded-lg px-1 py-0.5">
                  <button
                    onClick={(e) => {
                      e.preventDefault();
                      handleUpdateQuantity(-1);
                    }}
                    className="p-1 rounded hover:bg-white transition-colors"
                  >
                    <Minus className="w-3 h-3 text-primary-600" />
                  </button>
                  <span className="w-4 text-center text-xs font-medium text-primary-700">
                    {quantity}
                  </span>
                  <button
                    onClick={(e) => {
                      e.preventDefault();
                      handleUpdateQuantity(1);
                    }}
                    className="p-1 rounded hover:bg-white transition-colors"
                  >
                    <Plus className="w-3 h-3 text-primary-600" />
                  </button>
                </div>
              )}
            </div>
          </div>
        </motion.div>
      </Link>
    );
  }

  // Default variant
  return (
    <Link to={`/products/${product.slug}`}>
      <motion.div
        whileHover={{ y: -8 }}
        onHoverStart={() => setIsHovered(true)}
        onHoverEnd={() => setIsHovered(false)}
        className={cn(
          'group bg-white rounded-2xl shadow-card hover:shadow-elevated overflow-hidden transition-all duration-300',
          isOutOfStock && 'opacity-75',
          className
        )}
      >
        {/* Image Container */}
        <div className="relative aspect-[4/3] overflow-hidden bg-gray-100">
          {!imageLoaded && (
            <div className="absolute inset-0 bg-gray-200 animate-pulse" />
          )}
          <motion.img
            src={primaryImage?.url || '/placeholder-product.jpg'}
            alt={product.name}
            className={cn(
              'w-full h-full object-cover',
              !imageLoaded && 'opacity-0'
            )}
            animate={{ scale: isHovered ? 1.1 : 1 }}
            transition={{ duration: 0.5 }}
            onLoad={() => setImageLoaded(true)}
          />

          {/* Discount Badge */}
          {discountPercentage > 0 && (
            <motion.div
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              className="absolute top-3 left-3 px-2.5 py-1 bg-danger-500 text-white text-xs font-bold rounded-lg"
            >
              {discountPercentage}% OFF
            </motion.div>
          )}

          {/* Favorite Button */}
          <button
            onClick={handleFavoriteClick}
            className="absolute top-3 right-3 p-2.5 rounded-full bg-white/90 hover:bg-white shadow-md opacity-0 group-hover:opacity-100 transition-all transform translate-y-2 group-hover:translate-y-0"
            aria-label={isFavorite ? 'Remove from favorites' : 'Add to favorites'}
          >
            <Heart
              className={cn(
                'w-4 h-4 transition-colors',
                isFavorite ? 'fill-danger-500 text-danger-500' : 'text-gray-600'
              )}
            />
          </button>

          {/* Quick View Button */}
          <AnimatePresence>
            {showQuickView && isHovered && !isOutOfStock && (
              <motion.button
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: 20 }}
                onClick={handleQuickView}
                className="absolute bottom-3 left-3 right-3 py-2.5 bg-white/95 hover:bg-white text-gray-900 font-medium rounded-xl shadow-lg flex items-center justify-center gap-2 transition-colors"
              >
                <Eye className="w-4 h-4" />
                Quick View
              </motion.button>
            )}
          </AnimatePresence>

          {/* Stock Status Overlay */}
          {isOutOfStock && (
            <div className="absolute inset-0 bg-black/50 flex items-center justify-center">
              <span className="px-4 py-2 bg-white text-gray-900 font-medium rounded-xl">
                Out of Stock
              </span>
            </div>
          )}

          {/* Low Stock Badge */}
          {isLowStock && !isOutOfStock && (
            <div className="absolute bottom-3 left-3 px-2.5 py-1 bg-warning-500 text-white text-xs font-medium rounded-lg flex items-center gap-1">
              <AlertCircle className="w-3 h-3" />
              Only {product.quantity_available} left
            </div>
          )}
        </div>

        {/* Content */}
        <div className="p-4">
          {/* Product Name */}
          <h3 className="font-semibold text-gray-900 group-hover:text-primary-600 transition-colors line-clamp-2">
            {product.name}
          </h3>

          {/* Short Description */}
          {product.short_description && (
            <p className="text-sm text-gray-500 mt-1 line-clamp-1">
              {product.short_description}
            </p>
          )}

          {/* Tags */}
          {product.tags.length > 0 && (
            <div className="flex flex-wrap gap-1.5 mt-2">
              {product.tags.slice(0, 2).map((tag) => (
                <span
                  key={tag}
                  className="px-2 py-0.5 bg-gray-100 text-gray-600 text-xs rounded-full"
                >
                  {tag}
                </span>
              ))}
            </div>
          )}

          {/* Price & Add to Cart */}
          <div className="flex items-center justify-between mt-4">
            <div className="flex flex-col">
              <div className="flex items-center gap-2">
                <span className="text-lg font-bold text-gray-900">
                  {formatPrice(product.sale_price || product.base_price)}
                </span>
                {product.sale_price && (
                  <span className="text-sm text-gray-400 line-through">
                    {formatPrice(product.base_price)}
                  </span>
                )}
              </div>
              <span className="text-xs text-gray-500">
                {product.unit}
              </span>
            </div>

            {/* Add to Cart Button */}
            {quantity === 0 ? (
              <Button
                size="sm"
                onClick={(e) => {
                  e.preventDefault();
                  handleAddToCart();
                }}
                disabled={isOutOfStock}
                leftIcon={<Plus className="w-4 h-4" />}
              >
                Add
              </Button>
            ) : (
              <div className="flex items-center gap-2 bg-primary-50 rounded-xl p-1">
                <button
                  onClick={(e) => {
                    e.preventDefault();
                    handleUpdateQuantity(-1);
                  }}
                  className="p-2 rounded-lg hover:bg-white transition-colors"
                >
                  <Minus className="w-4 h-4 text-primary-600" />
                </button>
                <span className="w-8 text-center font-semibold text-primary-700">
                  {quantity}
                </span>
                <button
                  onClick={(e) => {
                    e.preventDefault();
                    handleUpdateQuantity(1);
                  }}
                  className="p-2 rounded-lg hover:bg-white transition-colors"
                >
                  <Plus className="w-4 h-4 text-primary-600" />
                </button>
              </div>
            )}
          </div>
        </div>
      </motion.div>
    </Link>
  );
}
