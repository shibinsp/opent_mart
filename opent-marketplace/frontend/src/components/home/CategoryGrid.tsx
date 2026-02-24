import { useRef } from 'react';
import { motion, useInView } from 'framer-motion';
import { Link } from 'react-router-dom';
import { 
  ShoppingBag, 
  Utensils, 
  Pill, 
  Croissant, 
  Flower2, 
  Dog,
  Coffee,
  Milk,
  Apple,
  Beef,
  Fish,
  Carrot,
  IceCream,
  Wine,
  Gift,
  type LucideIcon
} from 'lucide-react';
import type { Category } from '@types';
import { cn } from '@utils/cn';

// Extended category with icon mapping
interface CategoryWithIcon extends Category {
  icon: LucideIcon;
  color: string;
  bgColor: string;
  gradient: string;
}

const defaultCategories: CategoryWithIcon[] = [
  { 
    id: '1', 
    name: 'Groceries', 
    slug: 'groceries',
    description: 'Fresh groceries from local stores',
    icon: ShoppingBag, 
    color: 'text-green-600',
    bgColor: 'bg-green-50',
    gradient: 'from-green-500/20 to-green-600/5',
    level: 1,
    sort_order: 1,
    is_active: true
  },
  { 
    id: '2', 
    name: 'Restaurants', 
    slug: 'restaurants',
    description: 'Delicious food from nearby restaurants',
    icon: Utensils, 
    color: 'text-orange-600',
    bgColor: 'bg-orange-50',
    gradient: 'from-orange-500/20 to-orange-600/5',
    level: 1,
    sort_order: 2,
    is_active: true
  },
  { 
    id: '3', 
    name: 'Pharmacy', 
    slug: 'pharmacy',
    description: 'Medicines and health products',
    icon: Pill, 
    color: 'text-blue-600',
    bgColor: 'bg-blue-50',
    gradient: 'from-blue-500/20 to-blue-600/5',
    level: 1,
    sort_order: 3,
    is_active: true
  },
  { 
    id: '4', 
    name: 'Bakery', 
    slug: 'bakery',
    description: 'Fresh breads and pastries',
    icon: Croissant, 
    color: 'text-amber-600',
    bgColor: 'bg-amber-50',
    gradient: 'from-amber-500/20 to-amber-600/5',
    level: 1,
    sort_order: 4,
    is_active: true
  },
  { 
    id: '5', 
    name: 'Flowers', 
    slug: 'flowers',
    description: 'Beautiful floral arrangements',
    icon: Flower2, 
    color: 'text-pink-600',
    bgColor: 'bg-pink-50',
    gradient: 'from-pink-500/20 to-pink-600/5',
    level: 1,
    sort_order: 5,
    is_active: true
  },
  { 
    id: '6', 
    name: 'Pet Supplies', 
    slug: 'pet-supplies',
    description: 'Everything for your pets',
    icon: Dog, 
    color: 'text-purple-600',
    bgColor: 'bg-purple-50',
    gradient: 'from-purple-500/20 to-purple-600/5',
    level: 1,
    sort_order: 6,
    is_active: true
  },
  { 
    id: '7', 
    name: 'Coffee & Tea', 
    slug: 'coffee-tea',
    description: 'Premium beverages',
    icon: Coffee, 
    color: 'text-amber-700',
    bgColor: 'bg-amber-50',
    gradient: 'from-amber-600/20 to-amber-700/5',
    level: 1,
    sort_order: 7,
    is_active: true
  },
  { 
    id: '8', 
    name: 'Dairy', 
    slug: 'dairy',
    description: 'Fresh milk and dairy products',
    icon: Milk, 
    color: 'text-cyan-600',
    bgColor: 'bg-cyan-50',
    gradient: 'from-cyan-500/20 to-cyan-600/5',
    level: 1,
    sort_order: 8,
    is_active: true
  },
  { 
    id: '9', 
    name: 'Fruits', 
    slug: 'fruits',
    description: 'Fresh seasonal fruits',
    icon: Apple, 
    color: 'text-red-500',
    bgColor: 'bg-red-50',
    gradient: 'from-red-500/20 to-red-600/5',
    level: 1,
    sort_order: 9,
    is_active: true
  },
  { 
    id: '10', 
    name: 'Meat', 
    slug: 'meat',
    description: 'Fresh meat and poultry',
    icon: Beef, 
    color: 'text-rose-600',
    bgColor: 'bg-rose-50',
    gradient: 'from-rose-500/20 to-rose-600/5',
    level: 1,
    sort_order: 10,
    is_active: true
  },
  { 
    id: '11', 
    name: 'Seafood', 
    slug: 'seafood',
    description: 'Fresh fish and seafood',
    icon: Fish, 
    color: 'text-teal-600',
    bgColor: 'bg-teal-50',
    gradient: 'from-teal-500/20 to-teal-600/5',
    level: 1,
    sort_order: 11,
    is_active: true
  },
  { 
    id: '12', 
    name: 'Vegetables', 
    slug: 'vegetables',
    description: 'Fresh organic vegetables',
    icon: Carrot, 
    color: 'text-orange-500',
    bgColor: 'bg-orange-50',
    gradient: 'from-orange-500/20 to-orange-600/5',
    level: 1,
    sort_order: 12,
    is_active: true
  },
  { 
    id: '13', 
    name: 'Desserts', 
    slug: 'desserts',
    description: 'Sweet treats and ice cream',
    icon: IceCream, 
    color: 'text-pink-500',
    bgColor: 'bg-pink-50',
    gradient: 'from-pink-400/20 to-pink-500/5',
    level: 1,
    sort_order: 13,
    is_active: true
  },
  { 
    id: '14', 
    name: 'Beverages', 
    slug: 'beverages',
    description: 'Drinks and beverages',
    icon: Wine, 
    color: 'text-violet-600',
    bgColor: 'bg-violet-50',
    gradient: 'from-violet-500/20 to-violet-600/5',
    level: 1,
    sort_order: 14,
    is_active: true
  },
  { 
    id: '15', 
    name: 'Gifts', 
    slug: 'gifts',
    description: 'Gifts and special items',
    icon: Gift, 
    color: 'text-rose-500',
    bgColor: 'bg-rose-50',
    gradient: 'from-rose-400/20 to-rose-500/5',
    level: 1,
    sort_order: 15,
    is_active: true
  },
];

interface CategoryGridProps {
  categories?: CategoryWithIcon[];
  title?: string;
  subtitle?: string;
  columns?: 3 | 4 | 5 | 6;
  showViewAll?: boolean;
}

export function CategoryGrid({ 
  categories = defaultCategories,
  title = 'Shop by Category',
  subtitle = 'Find everything you need from local vendors',
  columns = 5,
  showViewAll = true,
}: CategoryGridProps) {
  const sectionRef = useRef<HTMLElement>(null);
  const isInView = useInView(sectionRef, { once: true, margin: '-100px' });

  const getGridClasses = () => {
    switch (columns) {
      case 3:
        return 'grid-cols-2 sm:grid-cols-3';
      case 4:
        return 'grid-cols-2 sm:grid-cols-3 lg:grid-cols-4';
      case 5:
        return 'grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5';
      case 6:
        return 'grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-6';
      default:
        return 'grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5';
    }
  };

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.05,
        delayChildren: 0.1,
      },
    },
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 20, scale: 0.9 },
    visible: {
      opacity: 1,
      y: 0,
      scale: 1,
      transition: {
        duration: 0.4,
        ease: [0.25, 0.46, 0.45, 0.94],
      },
    },
  };

  return (
    <section ref={sectionRef} className="py-16 lg:py-20 bg-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <motion.div 
          className="text-center mb-12"
          initial={{ opacity: 0, y: 20 }}
          animate={isInView ? { opacity: 1, y: 0 } : {}}
          transition={{ duration: 0.5 }}
        >
          <h2 className="text-3xl font-bold text-gray-900">
            {title}
          </h2>
          <p className="mt-3 text-lg text-gray-600 max-w-2xl mx-auto">
            {subtitle}
          </p>
        </motion.div>

        {/* Category Grid */}
        <motion.div
          variants={containerVariants}
          initial="hidden"
          animate={isInView ? 'visible' : 'hidden'}
          className={cn('grid gap-4 sm:gap-6', getGridClasses())}
        >
          {categories.map((category, index) => {
            const Icon = category.icon;
            return (
              <motion.div
                key={category.id}
                variants={itemVariants}
                whileHover={{ 
                  scale: 1.03,
                  transition: { duration: 0.2 }
                }}
                whileTap={{ scale: 0.98 }}
              >
                <Link
                  to={`/products?category=${category.slug}`}
                  className={cn(
                    'group block p-5 sm:p-6 rounded-2xl transition-all duration-300 h-full',
                    'border border-transparent hover:border-gray-200',
                    'bg-gradient-to-br hover:shadow-lg'
                  )}
                  style={{
                    background: `linear-gradient(135deg, var(--tw-gradient-from, white), var(--tw-gradient-to, white))`,
                  }}
                >
                  <div 
                    className={cn(
                      'absolute inset-0 rounded-2xl bg-gradient-to-br opacity-0 group-hover:opacity-100 transition-opacity duration-300',
                      category.gradient
                    )}
                  />
                  <div className="relative flex flex-col items-center text-center">
                    {/* Icon Container */}
                    <motion.div
                      whileHover={{ rotate: [0, -10, 10, 0], scale: 1.1 }}
                      transition={{ duration: 0.5 }}
                      className={cn(
                        'w-16 h-16 sm:w-20 sm:h-20 rounded-2xl flex items-center justify-center mb-4',
                        'shadow-sm group-hover:shadow-md transition-shadow duration-300',
                        category.bgColor
                      )}
                    >
                      <Icon className={cn('w-8 h-8 sm:w-10 sm:h-10', category.color)} />
                    </motion.div>

                    {/* Category Name */}
                    <h3 className="font-semibold text-gray-900 group-hover:text-gray-700 transition-colors text-base sm:text-lg">
                      {category.name}
                    </h3>

                    {/* Description (hidden on mobile) */}
                    {category.description && (
                      <p className="mt-1.5 text-sm text-gray-500 hidden sm:block line-clamp-2">
                        {category.description}
                      </p>
                    )}

                    {/* Explore Link */}
                    <motion.span
                      className="mt-3 text-sm font-medium text-primary-600 opacity-0 group-hover:opacity-100 transition-opacity duration-300 flex items-center gap-1"
                      initial={{ y: 10 }}
                      whileHover={{ x: 3 }}
                    >
                      Explore
                      <motion.span
                        animate={{ x: [0, 3, 0] }}
                        transition={{ duration: 1, repeat: Infinity }}
                      >
                        →
                      </motion.span>
                    </motion.span>
                  </div>
                </Link>
              </motion.div>
            );
          })}
        </motion.div>

        {/* View All Button */}
        {showViewAll && (
          <motion.div 
            className="mt-12 text-center"
            initial={{ opacity: 0, y: 20 }}
            animate={isInView ? { opacity: 1, y: 0 } : {}}
            transition={{ delay: 0.5 }}
          >
            <Link
              to="/categories"
              className="inline-flex items-center gap-2 px-6 py-3 bg-gray-100 hover:bg-gray-200 text-gray-900 font-medium rounded-xl transition-colors"
            >
              View All Categories
              <span>→</span>
            </Link>
          </motion.div>
        )}
      </div>
    </section>
  );
}

// Compact category list for sidebar/footer
interface CategoryListProps {
  categories?: CategoryWithIcon[];
  limit?: number;
  className?: string;
}

export function CategoryList({ 
  categories = defaultCategories.slice(0, 6), 
  limit = 6,
  className 
}: CategoryListProps) {
  const displayCategories = categories.slice(0, limit);

  return (
    <div className={cn('space-y-2', className)}>
      {displayCategories.map((category) => {
        const Icon = category.icon;
        return (
          <Link
            key={category.id}
            to={`/products?category=${category.slug}`}
            className="flex items-center gap-3 p-2 rounded-lg hover:bg-gray-100 transition-colors group"
          >
            <div className={cn('p-2 rounded-lg', category.bgColor)}>
              <Icon className={cn('w-4 h-4', category.color)} />
            </div>
            <span className="text-gray-700 group-hover:text-gray-900 transition-colors">
              {category.name}
            </span>
          </Link>
        );
      })}
    </div>
  );
}
