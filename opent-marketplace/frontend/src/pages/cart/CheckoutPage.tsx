import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { MapPin, CreditCard, Truck, Store, ChevronRight } from 'lucide-react';
import { Button } from '@components/common/Button';
import { useCart } from '@hooks/useCart';
import { useCreateOrder } from '@hooks/useOrders';
import { formatCurrency } from '@utils/format';
import { cn } from '@utils/cn';

export default function CheckoutPage() {
  const navigate = useNavigate();
  const { cart, isLoading: cartLoading } = useCart();
  const { mutate: createOrder, isPending: isCreatingOrder } = useCreateOrder();

  const [deliveryType, setDeliveryType] = useState<'delivery' | 'pickup'>('delivery');
  const [paymentMethod, setPaymentMethod] = useState('card');
  const [selectedAddress, setSelectedAddress] = useState<string>('');

  // Mock addresses - in real app, fetch from user addresses
  const addresses = [
    {
      id: '1',
      type: 'home',
      street: '123 Main St',
      city: 'San Francisco',
      state: 'CA',
      zip: '94102',
    },
    {
      id: '2',
      type: 'work',
      street: '456 Market St',
      city: 'San Francisco',
      state: 'CA',
      zip: '94103',
    },
  ];

  const handlePlaceOrder = () => {
    createOrder(
      {
        delivery_type: deliveryType,
        payment_method: paymentMethod,
        address_id: deliveryType === 'delivery' ? selectedAddress : undefined,
      },
      {
        onSuccess: (order) => {
          navigate(`/orders/${order.data.id}`);
        },
      }
    );
  };

  if (cartLoading) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-16 text-center sm:px-6 lg:px-8">
        <div className="animate-pulse space-y-4">
          <div className="h-8 w-48 rounded bg-gray-200 mx-auto" />
          <div className="h-96 rounded-xl bg-gray-200" />
        </div>
      </div>
    );
  }

  const items = cart?.data?.items || [];

  if (items.length === 0) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-16 text-center sm:px-6 lg:px-8">
        <h1 className="text-2xl font-bold text-gray-900">Your cart is empty</h1>
        <Button className="mt-6" onClick={() => navigate('/products')}>
          Continue Shopping
        </Button>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <h1 className="text-3xl font-bold text-gray-900">Checkout</h1>

      <div className="mt-8 grid gap-8 lg:grid-cols-3">
        {/* Main Content */}
        <div className="lg:col-span-2 space-y-6">
          {/* Delivery Type */}
          <section className="rounded-xl bg-white p-6 shadow-sm ring-1 ring-gray-100">
            <h2 className="text-lg font-semibold text-gray-900">Delivery Options</h2>
            <div className="mt-4 grid gap-4 sm:grid-cols-2">
              <button
                onClick={() => setDeliveryType('delivery')}
                className={cn(
                  'flex items-center gap-4 rounded-lg border-2 p-4 text-left transition-colors',
                  deliveryType === 'delivery'
                    ? 'border-primary-600 bg-primary-50'
                    : 'border-gray-200 hover:border-gray-300'
                )}
              >
                <div className="flex h-12 w-12 items-center justify-center rounded-full bg-primary-100 text-primary-600">
                  <Truck className="h-6 w-6" />
                </div>
                <div>
                  <p className="font-medium text-gray-900">Delivery</p>
                  <p className="text-sm text-gray-500">Delivered to your door</p>
                </div>
              </button>

              <button
                onClick={() => setDeliveryType('pickup')}
                className={cn(
                  'flex items-center gap-4 rounded-lg border-2 p-4 text-left transition-colors',
                  deliveryType === 'pickup'
                    ? 'border-primary-600 bg-primary-50'
                    : 'border-gray-200 hover:border-gray-300'
                )}
              >
                <div className="flex h-12 w-12 items-center justify-center rounded-full bg-primary-100 text-primary-600">
                  <Store className="h-6 w-6" />
                </div>
                <div>
                  <p className="font-medium text-gray-900">Pickup</p>
                  <p className="text-sm text-gray-500">Pick up from vendor</p>
                </div>
              </button>
            </div>
          </section>

          {/* Address Selection (for delivery) */}
          {deliveryType === 'delivery' && (
            <section className="rounded-xl bg-white p-6 shadow-sm ring-1 ring-gray-100">
              <div className="flex items-center justify-between">
                <h2 className="text-lg font-semibold text-gray-900">Delivery Address</h2>
                <Button variant="ghost" size="sm">
                  + Add New
                </Button>
              </div>
              <div className="mt-4 space-y-3">
                {addresses.map((address) => (
                  <label
                    key={address.id}
                    className={cn(
                      'flex cursor-pointer items-start gap-4 rounded-lg border-2 p-4 transition-colors',
                      selectedAddress === address.id
                        ? 'border-primary-600 bg-primary-50'
                        : 'border-gray-200 hover:border-gray-300'
                    )}
                  >
                    <input
                      type="radio"
                      name="address"
                      value={address.id}
                      checked={selectedAddress === address.id}
                      onChange={(e) => setSelectedAddress(e.target.value)}
                      className="mt-1 h-4 w-4 text-primary-600"
                    />
                    <div className="flex items-start gap-3">
                      <MapPin className="mt-0.5 h-5 w-5 text-gray-400" />
                      <div>
                        <p className="font-medium capitalize text-gray-900">
                          {address.type}
                        </p>
                        <p className="text-sm text-gray-600">
                          {address.street}, {address.city}, {address.state}{' '}
                          {address.zip}
                        </p>
                      </div>
                    </div>
                  </label>
                ))}
              </div>
            </section>
          )}

          {/* Payment Method */}
          <section className="rounded-xl bg-white p-6 shadow-sm ring-1 ring-gray-100">
            <h2 className="text-lg font-semibold text-gray-900">Payment Method</h2>
            <div className="mt-4 space-y-3">
              {[
                { id: 'card', name: 'Credit/Debit Card', icon: CreditCard },
                { id: 'cash', name: 'Cash on Delivery', icon: Truck },
              ].map((method) => (
                <label
                  key={method.id}
                  className={cn(
                    'flex cursor-pointer items-center gap-4 rounded-lg border-2 p-4 transition-colors',
                    paymentMethod === method.id
                      ? 'border-primary-600 bg-primary-50'
                      : 'border-gray-200 hover:border-gray-300'
                  )}
                >
                  <input
                    type="radio"
                    name="payment"
                    value={method.id}
                    checked={paymentMethod === method.id}
                    onChange={(e) => setPaymentMethod(e.target.value)}
                    className="h-4 w-4 text-primary-600"
                  />
                  <method.icon className="h-5 w-5 text-gray-400" />
                  <span className="font-medium text-gray-900">{method.name}</span>
                </label>
              ))}
            </div>
          </section>
        </div>

        {/* Order Summary */}
        <div className="lg:col-span-1">
          <div className="sticky top-24 rounded-xl bg-white p-6 shadow-sm ring-1 ring-gray-100">
            <h2 className="text-lg font-semibold text-gray-900">Order Summary</h2>

            {/* Items */}
            <div className="mt-4 max-h-48 space-y-3 overflow-y-auto">
              {items.map((item: any) => (
                <div key={item.id} className="flex justify-between text-sm">
                  <div>
                    <span className="font-medium text-gray-900">
                      {item.quantity}x
                    </span>{' '}
                    <span className="text-gray-600">{item.product_name}</span>
                  </div>
                  <span className="font-medium text-gray-900">
                    {formatCurrency(item.total_price)}
                  </span>
                </div>
              ))}
            </div>

            <div className="mt-4 space-y-3 border-t border-gray-100 pt-4">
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

            <Button
              fullWidth
              size="lg"
              className="mt-6"
              onClick={handlePlaceOrder}
              isLoading={isCreatingOrder}
              disabled={deliveryType === 'delivery' && !selectedAddress}
            >
              Place Order
            </Button>

            <p className="mt-4 text-center text-xs text-gray-500">
              By placing this order, you agree to our Terms of Service and
              Privacy Policy.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
