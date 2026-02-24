import { Link } from 'react-router-dom';
import { Trash2, Minus, Plus, ShoppingBag, ArrowRight } from 'lucide-react';
import { Button } from '@components/common/Button';
import { useCart } from '@hooks/useCart';
import { formatCurrency } from '@utils/format';
import { cn } from '@utils/cn';

export default function CartPage() {
  const {
    cart,
    isLoading,
    updateCartItem,
    removeFromCart,
    isUpdatingCartItem,
    isRemovingFromCart,
  } = useCart();

  if (isLoading) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-16 text-center sm:px-6 lg:px-8">
        <div className="animate-pulse space-y-4">
          <div className="h-8 w-48 rounded bg-gray-200 mx-auto" />
          <div className="h-64 rounded-xl bg-gray-200" />
        </div>
      </div>
    );
  }

  const items = cart?.data?.items || [];

  if (items.length === 0) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-16 text-center sm:px-6 lg:px-8">
        <div className="mx-auto flex h-24 w-24 items-center justify-center rounded-full bg-gray-100">
          <ShoppingBag className="h-12 w-12 text-gray-400" />
        </div>
        <h1 className="mt-6 text-2xl font-bold text-gray-900">Your cart is empty</h1>
        <p className="mt-2 text-gray-600">
          Looks like you haven't added anything to your cart yet.
        </p>
        <Link to="/products">
          <Button className="mt-6" size="lg">
            Start Shopping
          </Button>
        </Link>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <h1 className="text-3xl font-bold text-gray-900">Shopping Cart</h1>
      <p className="mt-2 text-gray-600">
        {items.length} {items.length === 1 ? 'item' : 'items'} in your cart
      </p>

      <div className="mt-8 grid gap-8 lg:grid-cols-3">
        {/* Cart Items */}
        <div className="lg:col-span-2 space-y-4">
          {items.map((item: any) => (
            <CartItem
              key={item.id}
              item={item}
              onUpdateQuantity={(quantity) =>
                updateCartItem({ itemId: item.id, quantity })
              }
              onRemove={() => removeFromCart(item.id)}
              isUpdating={isUpdatingCartItem}
              isRemoving={isRemovingFromCart}
            />
          ))}
        </div>

        {/* Order Summary */}
        <div className="lg:col-span-1">
          <div className="sticky top-24 rounded-xl bg-white p-6 shadow-sm ring-1 ring-gray-100">
            <h2 className="text-lg font-semibold text-gray-900">Order Summary</h2>
            
            <div className="mt-4 space-y-3">
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Subtotal</span>
                <span className="font-medium">
                  {formatCurrency(cart?.data?.subtotal || 0)}
                </span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Tax</span>
                <span className="font-medium">
                  {formatCurrency(cart?.data?.tax_amount || 0)}
                </span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-gray-600">Delivery Fee</span>
                <span className="font-medium">
                  {formatCurrency(cart?.data?.delivery_fee || 0)}
                </span>
              </div>
              {cart?.data?.discount_amount > 0 && (
                <div className="flex justify-between text-sm text-green-600">
                  <span>Discount</span>
                  <span className="font-medium">
                    -{formatCurrency(cart.data.discount_amount)}
                  </span>
                </div>
              )}
            </div>

            <div className="mt-4 border-t border-gray-100 pt-4">
              <div className="flex justify-between">
                <span className="text-lg font-semibold text-gray-900">Total</span>
                <span className="text-lg font-bold text-gray-900">
                  {formatCurrency(cart?.data?.total || 0)}
                </span>
              </div>
            </div>

            <Link to="/checkout">
              <Button fullWidth size="lg" className="mt-6" rightIcon={<ArrowRight className="h-4 w-4" />}>
                Proceed to Checkout
              </Button>
            </Link>

            <Link to="/products">
              <Button variant="outline" fullWidth className="mt-3">
                Continue Shopping
              </Button>
            </Link>
          </div>
        </div>
      </div>
    </div>
  );
}

function CartItem({
  item,
  onUpdateQuantity,
  onRemove,
  isUpdating,
  isRemoving,
}: {
  item: any;
  onUpdateQuantity: (quantity: number) => void;
  onRemove: () => void;
  isUpdating: boolean;
  isRemoving: boolean;
}) {
  return (
    <div className="flex gap-4 rounded-xl bg-white p-4 shadow-sm ring-1 ring-gray-100">
      <div className="h-24 w-24 shrink-0 overflow-hidden rounded-lg bg-gray-100">
        <img
          src={item.product_image || '/placeholder-product.jpg'}
          alt={item.product_name}
          className="h-full w-full object-cover"
        />
      </div>

      <div className="flex flex-1 flex-col justify-between">
        <div>
          <div className="flex items-start justify-between">
            <div>
              <h3 className="font-medium text-gray-900">{item.product_name}</h3>
              {item.variant_name && (
                <p className="text-sm text-gray-500">{item.variant_name}</p>
              )}
            </div>
            <button
              onClick={onRemove}
              disabled={isRemoving}
              className="text-gray-400 hover:text-red-500 disabled:opacity-50"
            >
              <Trash2 className="h-5 w-5" />
            </button>
          </div>
          {item.special_instructions && (
            <p className="mt-1 text-xs text-gray-500">
              Note: {item.special_instructions}
            </p>
          )}
        </div>

        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <button
              onClick={() => onUpdateQuantity(item.quantity - 1)}
              disabled={item.quantity <= 1 || isUpdating}
              className="rounded-lg border border-gray-300 p-1.5 hover:bg-gray-50 disabled:opacity-50"
            >
              <Minus className="h-4 w-4" />
            </button>
            <span className="w-8 text-center font-medium">{item.quantity}</span>
            <button
              onClick={() => onUpdateQuantity(item.quantity + 1)}
              disabled={item.quantity >= item.max_quantity || isUpdating}
              className="rounded-lg border border-gray-300 p-1.5 hover:bg-gray-50 disabled:opacity-50"
            >
              <Plus className="h-4 w-4" />
            </button>
          </div>
          <span className="font-semibold text-gray-900">
            {formatCurrency(item.total_price)}
          </span>
        </div>
      </div>
    </div>
  );
}
