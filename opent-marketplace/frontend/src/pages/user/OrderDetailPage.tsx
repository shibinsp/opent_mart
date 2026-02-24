import { useParams, Link } from 'react-router-dom';
import { ArrowLeft, Package, Truck, MapPin, Phone, MessageSquare } from 'lucide-react';
import { Button } from '@components/common/Button';
import { Badge } from '@components/common/Badge';
import { useOrder, useCancelOrder } from '@hooks/useOrders';
import { SkeletonText } from '@components/common/LoadingSpinner';
import { formatCurrency, formatDateTime } from '@utils/format';
import { ORDER_STATUS_COLORS } from '@utils/constants';
import { cn } from '@utils/cn';

export default function OrderDetailPage() {
  const { id } = useParams<{ id: string }>();
  const { data: order, isLoading } = useOrder(id || '');
  const { mutate: cancelOrder, isPending: isCancelling } = useCancelOrder();

  if (isLoading) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-8 sm:px-6 lg:px-8">
        <SkeletonText lines={10} />
      </div>
    );
  }

  if (!order?.data) {
    return (
      <div className="mx-auto max-w-3xl px-4 py-16 text-center sm:px-6 lg:px-8">
        <h1 className="text-2xl font-bold text-gray-900">Order not found</h1>
        <Link to="/orders" className="mt-4 inline-block text-primary-600 hover:underline">
          Back to orders
        </Link>
      </div>
    );
  }

  const o = order.data;
  const statusColor = ORDER_STATUS_COLORS[o.status as keyof typeof ORDER_STATUS_COLORS] || 'bg-gray-100 text-gray-800';
  const canCancel = ['pending', 'confirmed'].includes(o.status);

  return (
    <div className="mx-auto max-w-3xl px-4 py-8 sm:px-6 lg:px-8">
      {/* Header */}
      <Link
        to="/orders"
        className="inline-flex items-center gap-2 text-sm text-gray-600 hover:text-gray-900"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to orders
      </Link>

      <div className="mt-6 flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">
            Order #{o.order_number}
          </h1>
          <p className="mt-1 text-sm text-gray-500">
            Placed on {formatDateTime(o.created_at)}
          </p>
        </div>
        <Badge className={cn('self-start', statusColor)}>
          {o.status.replace(/_/g, ' ')}
        </Badge>
      </div>

      {/* Progress */}
      <div className="mt-8 rounded-xl bg-white p-6 shadow-sm ring-1 ring-gray-100">
        <OrderProgress status={o.status} />
      </div>

      {/* Items */}
      <div className="mt-6 rounded-xl bg-white p-6 shadow-sm ring-1 ring-gray-100">
        <h2 className="font-semibold text-gray-900">Order Items</h2>
        <div className="mt-4 space-y-4">
          {o.items?.map((item: any) => (
            <div key={item.id} className="flex gap-4">
              <div className="h-20 w-20 shrink-0 overflow-hidden rounded-lg bg-gray-100">
                <img
                  src={item.product_image || '/placeholder-product.jpg'}
                  alt={item.product_name}
                  className="h-full w-full object-cover"
                />
              </div>
              <div className="flex flex-1 flex-col justify-between">
                <div>
                  <h3 className="font-medium text-gray-900">{item.product_name}</h3>
                  {item.variant_name && (
                    <p className="text-sm text-gray-500">{item.variant_name}</p>
                  )}
                  <p className="text-sm text-gray-500">Qty: {item.quantity}</p>
                </div>
                <p className="font-medium text-gray-900">
                  {formatCurrency(item.total_price)}
                </p>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Delivery Info */}
      <div className="mt-6 rounded-xl bg-white p-6 shadow-sm ring-1 ring-gray-100">
        <h2 className="font-semibold text-gray-900">Delivery Information</h2>
        <div className="mt-4 space-y-4">
          <div className="flex items-start gap-3">
            <MapPin className="mt-0.5 h-5 w-5 text-gray-400" />
            <div>
              <p className="font-medium text-gray-900">Delivery Address</p>
              <p className="text-sm text-gray-600">
                {o.delivery_address?.street_address}
                <br />
                {o.delivery_address?.city}, {o.delivery_address?.state}{' '}
                {o.delivery_address?.postal_code}
              </p>
            </div>
          </div>
          {o.estimated_delivery_time && (
            <div className="flex items-center gap-3">
              <Truck className="h-5 w-5 text-gray-400" />
              <div>
                <p className="font-medium text-gray-900">Estimated Delivery</p>
                <p className="text-sm text-gray-600">{o.estimated_delivery_time}</p>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Payment Summary */}
      <div className="mt-6 rounded-xl bg-white p-6 shadow-sm ring-1 ring-gray-100">
        <h2 className="font-semibold text-gray-900">Payment Summary</h2>
        <div className="mt-4 space-y-2">
          <div className="flex justify-between text-sm">
            <span className="text-gray-600">Subtotal</span>
            <span>{formatCurrency(o.pricing?.subtotal || 0)}</span>
          </div>
          <div className="flex justify-between text-sm">
            <span className="text-gray-600">Tax</span>
            <span>{formatCurrency(o.pricing?.tax_amount || 0)}</span>
          </div>
          <div className="flex justify-between text-sm">
            <span className="text-gray-600">Delivery Fee</span>
            <span>{formatCurrency(o.pricing?.delivery_fee || 0)}</span>
          </div>
          {o.pricing?.discount_amount > 0 && (
            <div className="flex justify-between text-sm text-green-600">
              <span>Discount</span>
              <span>-{formatCurrency(o.pricing.discount_amount)}</span>
            </div>
          )}
          <div className="border-t border-gray-100 pt-2">
            <div className="flex justify-between font-semibold">
              <span>Total</span>
              <span>{formatCurrency(o.pricing?.total || 0)}</span>
            </div>
          </div>
        </div>
        <div className="mt-4">
          <p className="text-sm text-gray-600">
            Paid via{' '}
            <span className="font-medium capitalize">
              {o.payment_method?.replace(/_/g, ' ')}
            </span>
          </p>
        </div>
      </div>

      {/* Actions */}
      {canCancel && (
        <div className="mt-6">
          <Button
            variant="danger"
            fullWidth
            isLoading={isCancelling}
            onClick={() => {
              if (confirm('Are you sure you want to cancel this order?')) {
                cancelOrder({ orderId: o.id });
              }
            }}
          >
            Cancel Order
          </Button>
        </div>
      )}
    </div>
  );
}

function OrderProgress({ status }: { status: string }) {
  const steps = [
    { key: 'pending', label: 'Order Placed', icon: Package },
    { key: 'confirmed', label: 'Confirmed', icon: Package },
    { key: 'preparing', label: 'Preparing', icon: Package },
    { key: 'out_for_delivery', label: 'Out for Delivery', icon: Truck },
    { key: 'delivered', label: 'Delivered', icon: Package },
  ];

  const currentStep = steps.findIndex((s) => s.key === status);
  const progress = status === 'cancelled' ? -1 : currentStep;

  if (status === 'cancelled') {
    return (
      <div className="text-center text-red-600">
        <p className="font-medium">This order has been cancelled</p>
      </div>
    );
  }

  return (
    <div className="relative">
      <div className="absolute left-0 top-1/2 h-0.5 w-full -translate-y-1/2 bg-gray-200" />
      <div
        className="absolute left-0 top-1/2 h-0.5 -translate-y-1/2 bg-primary-600 transition-all"
        style={{ width: `${(Math.max(0, progress) / (steps.length - 1)) * 100}%` }}
      />
      <div className="relative flex justify-between">
        {steps.map((step, index) => {
          const Icon = step.icon;
          const isCompleted = index <= progress;
          const isCurrent = index === progress;

          return (
            <div key={step.key} className="flex flex-col items-center">
              <div
                className={cn(
                  'flex h-10 w-10 items-center justify-center rounded-full border-2 transition-colors',
                  isCompleted
                    ? 'border-primary-600 bg-primary-600 text-white'
                    : 'border-gray-300 bg-white text-gray-400'
                )}
              >
                <Icon className="h-5 w-5" />
              </div>
              <span
                className={cn(
                  'mt-2 text-xs font-medium',
                  isCompleted ? 'text-gray-900' : 'text-gray-400'
                )}
              >
                {step.label}
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
}
