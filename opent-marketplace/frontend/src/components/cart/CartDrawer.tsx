import { useEffect, useMemo } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  X, 
  Plus, 
  Minus, 
  Trash2, 
  ShoppingBag, 
  ArrowRight,
  MapPin,
  Store,
  AlertCircle
} from 'lucide-react';
import { Link } from 'react-router-dom';
import { Button } from '@components/common/Button';
import { cn } from '@utils/cn';
import type { Cart, CartItem } from '@types';

interface CartDrawerProps {
  isOpen: boolean;
  onClose: () => void;
  cart: Cart | null;
  onUpdateQuantity: (itemId: string, quantity: number) => void;
  onRemoveItem: (itemId: string) => void;
  onClearCart: () => void;
}

// Group cart items by vendor (for multi-vendor support)
interface VendorGroup {
  vendorId: string;
  vendorName: string;
  items: CartItem[];
  subtotal: number;
}

export function CartDrawer({
  isOpen,
  onClose,
  cart,
  onUpdateQuantity,
  onRemoveItem,
  onClearCart,
}: CartDrawerProps) {
  // Lock body scroll when drawer is open
  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = 'hidden';
    } else {
      document.body.style.overflow = '';
    }
    return () => {
      document.body.style.overflow = '';
    };
  }, [isOpen]);

  // Group items by vendor
  const vendorGroups = useMemo(() => {
    if (!cart?.items) return [];
    
    const groups: Record<string, VendorGroup> = {};
    
    cart.items.forEach((item) => {
      if (!groups[cart.vendor_id]) {
        groups[cart.vendor_id] = {
          vendorId: cart.vendor_id,
          vendorName: cart.vendor_name,
          items: [],
          subtotal: 0,
        };
      }
      groups[cart.vendor_id].items.push(item);
      groups[cart.vendor_id].subtotal += item.total_price;
    });
    
    return Object.values(groups);
  }, [cart]);

  const formatPrice = (price: number) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0,
    }).format(price);
  };

  const overlayVariants = {
    hidden: { opacity: 0 },
    visible: { opacity: 1 },
  };

  const drawerVariants = {
    hidden: { x: '100%' },
    visible: { 
      x: 0,
      transition: {
        type: 'spring',
        damping: 30,
        stiffness: 300,
      }
    },
    exit: { 
      x: '100%',
      transition: {
        type: 'spring',
        damping: 30,
        stiffness: 300,
      }
    },
  };

  const itemVariants = {
    hidden: { opacity: 0, x: 20 },
    visible: { opacity: 1, x: 0 },
    exit: { opacity: 0, x: -20 },
  };

  // Empty cart state
  if (!cart || cart.items.length === 0) {
    return (
      <AnimatePresence>
        {isOpen && (
          <>
            {/* Overlay */}
            <motion.div
              variants={overlayVariants}
              initial="hidden"
              animate="visible"
              exit="hidden"
              onClick={onClose}
              className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50"
            />

            {/* Drawer */}
            <motion.div
              variants={drawerVariants}
              initial="hidden"
              animate="visible"
              exit="exit"
              className="fixed top-0 right-0 h-full w-full max-w-md bg-white shadow-2xl z-50 flex flex-col"
            >
              {/* Header */}
              <div className="flex items-center justify-between p-4 border-b border-gray-100">
                <h2 className="text-lg font-semibold text-gray-900">Your Cart</h2>
                <button
                  onClick={onClose}
                  className="p-2 rounded-full hover:bg-gray-100 transition-colors"
                  aria-label="Close cart"
                >
                  <X className="w-5 h-5 text-gray-600" />
                </button>
              </div>

              {/* Empty State */}
              <div className="flex-1 flex flex-col items-center justify-center p-8">
                <div className="w-24 h-24 rounded-full bg-gray-100 flex items-center justify-center mb-4">
                  <ShoppingBag className="w-12 h-12 text-gray-400" />
                </div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">
                  Your cart is empty
                </h3>
                <p className="text-gray-500 text-center mb-6">
                  Looks like you haven't added anything to your cart yet.
                </p>
                <Button onClick={onClose} size="lg">
                  Start Shopping
                </Button>
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>
    );
  }

  return (
    <AnimatePresence>
      {isOpen && (
        <>
          {/* Overlay */}
          <motion.div
            variants={overlayVariants}
            initial="hidden"
            animate="visible"
            exit="hidden"
            onClick={onClose}
            className="fixed inset-0 bg-black/50 backdrop-blur-sm z-50"
          />

          {/* Drawer */}
          <motion.div
            variants={drawerVariants}
            initial="hidden"
            animate="visible"
            exit="exit"
            className="fixed top-0 right-0 h-full w-full max-w-lg bg-white shadow-2xl z-50 flex flex-col"
          >
            {/* Header */}
            <div className="flex items-center justify-between p-4 border-b border-gray-100">
              <div>
                <h2 className="text-lg font-semibold text-gray-900">
                  Your Cart ({cart.item_count} items)
                </h2>
                <p className="text-sm text-gray-500">
                  From {vendorGroups.length} vendor{vendorGroups.length > 1 ? 's' : ''}
                </p>
              </div>
              <div className="flex items-center gap-2">
                <button
                  onClick={onClearCart}
                  className="p-2 text-gray-500 hover:text-danger-600 hover:bg-danger-50 rounded-full transition-colors"
                  aria-label="Clear cart"
                >
                  <Trash2 className="w-5 h-5" />
                </button>
                <button
                  onClick={onClose}
                  className="p-2 rounded-full hover:bg-gray-100 transition-colors"
                  aria-label="Close cart"
                >
                  <X className="w-5 h-5 text-gray-600" />
                </button>
              </div>
            </div>

            {/* Cart Items */}
            <div className="flex-1 overflow-y-auto">
              {vendorGroups.map((group) => (
                <div key={group.vendorId} className="border-b border-gray-100 last:border-b-0">
                  {/* Vendor Header */}
                  <div className="sticky top-0 bg-gray-50/95 backdrop-blur-sm px-4 py-3 flex items-center gap-2">
                    <Store className="w-4 h-4 text-primary-600" />
                    <span className="font-medium text-gray-900">{group.vendorName}</span>
                    <span className="text-sm text-gray-500 ml-auto">
                      {formatPrice(group.subtotal)}
                    </span>
                  </div>

                  {/* Items */}
                  <div className="p-4 space-y-4">
                    <AnimatePresence mode="popLayout">
                      {group.items.map((item) => (
                        <motion.div
                          key={item.id}
                          layout
                          variants={itemVariants}
                          initial="hidden"
                          animate="visible"
                          exit="exit"
                          className={cn(
                            'flex gap-4 p-3 rounded-xl bg-gray-50',
                            !item.is_available && 'opacity-60'
                          )}
                        >
                          {/* Product Image */}
                          <div className="w-20 h-20 rounded-lg bg-white overflow-hidden flex-shrink-0">
                            <img
                              src={item.product_image || '/placeholder-product.jpg'}
                              alt={item.product_name}
                              className="w-full h-full object-cover"
                            />
                          </div>

                          {/* Product Info */}
                          <div className="flex-1 min-w-0">
                            <h4 className="font-medium text-gray-900 line-clamp-2">
                              {item.product_name}
                            </h4>
                            {item.variant_name && (
                              <p className="text-sm text-gray-500">{item.variant_name}</p>
                            )}
                            
                            {/* Price */}
                            <p className="text-sm font-medium text-gray-900 mt-1">
                              {formatPrice(item.unit_price)}
                              {item.quantity > 1 && (
                                <span className="text-gray-500 font-normal">
                                  {' '}× {item.quantity}
                                </span>
                              )}
                            </p>

                            {/* Unavailable Warning */}
                            {!item.is_available && (
                              <p className="text-xs text-danger-600 flex items-center gap-1 mt-1">
                                <AlertCircle className="w-3 h-3" />
                                Currently unavailable
                              </p>
                            )}
                          </div>

                          {/* Quantity Controls */}
                          <div className="flex flex-col items-end justify-between">
                            <button
                              onClick={() => onRemoveItem(item.id)}
                              className="p-1.5 text-gray-400 hover:text-danger-600 hover:bg-danger-50 rounded-lg transition-colors"
                              aria-label="Remove item"
                            >
                              <Trash2 className="w-4 h-4" />
                            </button>

                            <div className="flex items-center gap-2 bg-white rounded-lg p-1 shadow-sm">
                              <button
                                onClick={() => onUpdateQuantity(item.id, item.quantity - 1)}
                                className="p-1.5 rounded hover:bg-gray-100 transition-colors"
                                aria-label="Decrease quantity"
                              >
                                <Minus className="w-4 h-4 text-gray-600" />
                              </button>
                              <span className="w-6 text-center font-medium text-gray-900">
                                {item.quantity}
                              </span>
                              <button
                                onClick={() => onUpdateQuantity(item.id, item.quantity + 1)}
                                disabled={item.quantity >= item.max_quantity}
                                className="p-1.5 rounded hover:bg-gray-100 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
                                aria-label="Increase quantity"
                              >
                                <Plus className="w-4 h-4 text-gray-600" />
                              </button>
                            </div>
                          </div>
                        </motion.div>
                      ))}
                    </AnimatePresence>
                  </div>
                </div>
              ))}
            </div>

            {/* Footer - Price Summary */}
            <div className="border-t border-gray-100 bg-gray-50 p-4 space-y-4">
              {/* Delivery Location */}
              <div className="flex items-center gap-2 text-sm text-gray-600 bg-white p-3 rounded-xl">
                <MapPin className="w-4 h-4 text-primary-600 flex-shrink-0" />
                <span className="truncate">Delivering to your location</span>
                <button className="text-primary-600 font-medium ml-auto whitespace-nowrap">
                  Change
                </button>
              </div>

              {/* Price Breakdown */}
              <div className="space-y-2 text-sm">
                <div className="flex justify-between text-gray-600">
                  <span>Subtotal</span>
                  <span>{formatPrice(cart.subtotal)}</span>
                </div>
                {cart.delivery_fee > 0 && (
                  <div className="flex justify-between text-gray-600">
                    <span>Delivery Fee</span>
                    <span>{formatPrice(cart.delivery_fee)}</span>
                  </div>
                )}
                {cart.tax_amount > 0 && (
                  <div className="flex justify-between text-gray-600">
                    <span>Taxes</span>
                    <span>{formatPrice(cart.tax_amount)}</span>
                  </div>
                )}
                {cart.discount_amount > 0 && (
                  <div className="flex justify-between text-success-600">
                    <span>Discount</span>
                    <span>-{formatPrice(cart.discount_amount)}</span>
                  </div>
                )}
                <div className="pt-2 border-t border-gray-200 flex justify-between text-lg font-semibold text-gray-900">
                  <span>Total</span>
                  <span>{formatPrice(cart.total)}</span>
                </div>
              </div>

              {/* Checkout Button */}
              <Link to="/checkout" onClick={onClose}>
                <Button
                  size="lg"
                  fullWidth
                  rightIcon={<ArrowRight className="w-5 h-5" />}
                >
                  Proceed to Checkout
                </Button>
              </Link>

              <p className="text-xs text-gray-500 text-center">
                Taxes and shipping calculated at checkout
              </p>
            </div>
          </motion.div>
        </>
      )}
    </AnimatePresence>
  );
}
