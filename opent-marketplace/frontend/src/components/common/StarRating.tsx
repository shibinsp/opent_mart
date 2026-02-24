import { useState } from 'react';
import { motion } from 'framer-motion';
import { Star } from 'lucide-react';
import { cn } from '@utils/cn';

interface StarRatingProps {
  rating: number;
  maxRating?: number;
  size?: 'xs' | 'sm' | 'md' | 'lg' | 'xl';
  showValue?: boolean;
  reviewCount?: number;
  interactive?: boolean;
  onRate?: (rating: number) => void;
  className?: string;
}

export function StarRating({
  rating,
  maxRating = 5,
  size = 'md',
  showValue = false,
  reviewCount,
  interactive = false,
  onRate,
  className,
}: StarRatingProps) {
  const [hoverRating, setHoverRating] = useState(0);
  const [localRating, setLocalRating] = useState(rating);

  const sizeClasses = {
    xs: 'w-3 h-3',
    sm: 'w-4 h-4',
    md: 'w-5 h-5',
    lg: 'w-6 h-6',
    xl: 'w-8 h-8',
  };

  const handleRate = (value: number) => {
    if (!interactive) return;
    setLocalRating(value);
    onRate?.(value);
  };

  const displayRating = interactive ? localRating : rating;
  const effectiveRating = hoverRating || displayRating;

  const renderStar = (index: number) => {
    const starValue = index + 1;
    const isFilled = effectiveRating >= starValue;
    const isHalf = !isFilled && effectiveRating >= starValue - 0.5;

    return (
      <motion.button
        key={index}
        type="button"
        whileHover={interactive ? { scale: 1.2 } : undefined}
        whileTap={interactive ? { scale: 0.9 } : undefined}
        onClick={() => handleRate(starValue)}
        onMouseEnter={() => interactive && setHoverRating(starValue)}
        onMouseLeave={() => interactive && setHoverRating(0)}
        className={cn(
          'relative focus:outline-none',
          interactive ? 'cursor-pointer' : 'cursor-default'
        )}
        disabled={!interactive}
        aria-label={`${starValue} star${starValue !== 1 ? 's' : ''}`}
      >
        {/* Background star (empty) */}
        <Star
          className={cn(
            sizeClasses[size],
            'text-gray-300',
            'transition-colors duration-200'
          )}
        />
        
        {/* Filled star overlay */}
        <div
          className={cn(
            'absolute inset-0 overflow-hidden transition-all duration-200',
            isFilled ? 'w-full' : isHalf ? 'w-1/2' : 'w-0'
          )}
        >
          <Star
            className={cn(
              sizeClasses[size],
              'fill-warning-400 text-warning-400'
            )}
          />
        </div>
      </motion.button>
    );
  };

  return (
    <div className={cn('flex items-center gap-1', className)}>
      <div className="flex items-center gap-0.5">
        {Array.from({ length: maxRating }).map((_, index) => renderStar(index))}
      </div>
      
      {showValue && (
        <span className="ml-1 text-sm font-medium text-gray-700">
          {displayRating.toFixed(1)}
        </span>
      )}
      
      {reviewCount !== undefined && reviewCount > 0 && (
        <span className="ml-1 text-sm text-gray-500">
          ({reviewCount.toLocaleString()})
        </span>
      )}
    </div>
  );
}

// Interactive rating input component
interface RatingInputProps {
  value: number;
  onChange: (value: number) => void;
  size?: 'sm' | 'md' | 'lg';
  label?: string;
  error?: string;
}

export function RatingInput({
  value,
  onChange,
  size = 'md',
  label,
  error,
}: RatingInputProps) {
  const [hoverValue, setHoverValue] = useState(0);

  const sizeClasses = {
    sm: 'w-6 h-6',
    md: 'w-8 h-8',
    lg: 'w-10 h-10',
  };

  const labels = ['Poor', 'Fair', 'Good', 'Very Good', 'Excellent'];
  const currentLabel = hoverValue > 0 ? labels[hoverValue - 1] : value > 0 ? labels[value - 1] : '';

  return (
    <div className="space-y-2">
      {label && (
        <label className="block text-sm font-medium text-gray-700">
          {label}
        </label>
      )}
      
      <div className="flex items-center gap-1">
        {[1, 2, 3, 4, 5].map((star) => (
          <motion.button
            key={star}
            type="button"
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.95 }}
            onClick={() => onChange(star)}
            onMouseEnter={() => setHoverValue(star)}
            onMouseLeave={() => setHoverValue(0)}
            className="p-1 focus:outline-none focus-visible:ring-2 focus-visible:ring-primary-500 rounded-lg"
          >
            <Star
              className={cn(
                sizeClasses[size],
                'transition-all duration-200',
                (hoverValue || value) >= star
                  ? 'fill-warning-400 text-warning-400'
                  : 'text-gray-300 hover:text-gray-400'
              )}
            />
          </motion.button>
        ))}
        
        {currentLabel && (
          <motion.span
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            className="ml-2 text-sm font-medium text-gray-600"
          >
            {currentLabel}
          </motion.span>
        )}
      </div>
      
      {error && (
        <p className="text-sm text-danger-600">{error}</p>
      )}
    </div>
  );
}

// Compact rating badge for inline display
interface RatingBadgeProps {
  rating: number;
  reviewCount?: number;
  size?: 'sm' | 'md';
  variant?: 'default' | 'filled';
  className?: string;
}

export function RatingBadge({
  rating,
  reviewCount,
  size = 'sm',
  variant = 'default',
  className,
}: RatingBadgeProps) {
  const sizeClasses = {
    sm: 'text-xs px-1.5 py-0.5 gap-0.5',
    md: 'text-sm px-2 py-1 gap-1',
  };

  const starSizes = {
    sm: 'w-3 h-3',
    md: 'w-4 h-4',
  };

  return (
    <div
      className={cn(
        'inline-flex items-center rounded-lg font-medium',
        variant === 'filled'
          ? 'bg-warning-50 text-warning-700'
          : 'bg-gray-100 text-gray-700',
        sizeClasses[size],
        className
      )}
    >
      <Star className={cn(starSizes[size], 'fill-warning-400 text-warning-400')} />
      <span>{rating.toFixed(1)}</span>
      {reviewCount !== undefined && (
        <span className="text-gray-500">({reviewCount})</span>
      )}
    </div>
  );
}
