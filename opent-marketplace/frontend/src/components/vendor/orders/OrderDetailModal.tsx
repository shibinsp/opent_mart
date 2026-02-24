import { useState } from 'react';
import { Dialog, Transition } from '@headlessui/react';
import { Fragment } from 'react';
import { cn } from '@utils/cn';
import { Badge } from '@components/common/Badge';
import { Button } from '@components/common/Button';
import {
  X,
  Clock,
  Package,
  ChefHat,
  Bike,
  CheckCircle,
  MapPin,
  Phone,
  User,
  Printer,
  FileText,
  MessageSquare,
  Copy,
} from 'lucide-react';
import type { Order, OrderStatus, TrackingEvent } from '@/types/index';

interface OrderDetailModalProps {
  order: Order | null;
  isOpen: boolean;
  onClose: () => void;
  onPrintInvoice: (orderId: string) => void;
  onUpdateStatus: (orderId: string, status: OrderStatus) => void;
}

const statusConfig: Record<
  OrderStatus,
  { label: string; variant: 'default' | 'primary' | 'success' | 'warning' | 'danger' | 'info'; icon: React.ElementType; color: string }
> = {
  pending: { label: 'Pending', variant: 'warning', icon: Clock, color: 'text-warning-600' },
  confirmed: { label: 'Confirmed', variant: 'primary', icon: CheckCircle, color: 'text-primary-600' },
  preparing: { label: 'Preparing', variant: 'info', icon: ChefHat, color: 'text-blue-600' },
  ready_for_pickup: { label: 'Ready for Pickup', variant: 'success', icon: Package, color: 'text-green-600' },
  out_for_delivery: { label: 'Out for Delivery', variant: 'primary', icon: Bike, color: 'text-primary-600' },
  delivered: { label: 'Delivered', variant: 'success', icon: CheckCircle, color: 'text-green-600' },
  cancelled: { label: 'Cancelled', variant: 'danger', icon: X, color: 'text-danger-600' },
  refunded: { label: 'Refunded', variant: 'default', icon: X, color: 'text-gray-600' },
};

const statusFlow: OrderStatus[] = [
  'pending',
  'confirmed',
  'preparing',
  'ready_for_pickup',
  'out_for_delivery',
  'delivered',
];

function Timeline({ events, currentStatus }: { events: TrackingEvent[]; currentStatus: OrderStatus }) {
  const currentIndex = statusFlow.indexOf(currentStatus);

  return (
    <div className="space-y-0">
      {statusFlow.map((status, index) => {
        const statusInfo = statusConfig[status];
        const StatusIcon = statusInfo.icon;
        const isCompleted = index <= currentIndex && currentStatus !== 'cancelled' && currentStatus !== 'refunded';
        const isCurrent = index === currentIndex && currentStatus !== 'cancelled' && currentStatus !== 'refunded';
        const event = events.find((e) => e.status === status);

        return (
          <div key={status} className="relative flex gap-4 pb-8 last:pb-0">
            {/* Line */}
            {index < statusFlow.length - 1 && (
              <div
                className={cn(
                  'absolute left-5 top-10 h-full w-0.5',
                  isCompleted ? 'bg-primary-500' : 'bg-gray-200'
                )}
              />
            )}

            {/* Icon */}
            <div
              className={cn(
                'relative z-10 flex h-10 w-10 items-center justify-center rounded-full border-2',
                isCompleted
                  ? 'border-primary-500 bg-primary-500'
                  : isCurrent
                  ? 'border-primary-500 bg-white'
                  : 'border-gray-200 bg-white'
              )}
            >
              <StatusIcon
                className={cn(
                  'h-5 w-5',
                  isCompleted ? 'text-white' : isCurrent ? statusInfo.color : 'text-gray-400'
                )}
              />
            </div>

            {/* Content */}
            <div className="flex-1 pt-1">
              <p
                className={cn(
                  'font-medium',
                  isCompleted || isCurrent ? 'text-gray-900' : 'text-gray-500'
                )}
              >
                {statusInfo.label}
              </p>
              {event && (
                <p className="mt-1 text-sm text-gray-500">
                  {new Date(event.timestamp).toLocaleString('en-IN', {
                    day: 'numeric',
                    month: 'short',
                    hour: '2-digit',
                    minute: '2-digit',
                  })}
                </p>
              )}
              {event?.description && (
                <p className="mt-1 text-sm text-gray-600">{event.description}</p>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}

export function OrderDetailModal({
  order,
  isOpen,
  onClose,
  onPrintInvoice,
  onUpdateStatus,
}: OrderDetailModalProps) {
  const [copiedOrderNumber, setCopiedOrderNumber] = useState(false);

  if (!order) return null;

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 2,
    }).format(amount);
  };

  const copyOrderNumber = () => {
    navigator.clipboard.writeText(order.order_number);
    setCopiedOrderNumber(true);
    setTimeout(() => setCopiedOrderNumber(false), 2000);
  };

  const status = statusConfig[order.status];

  return (
    <Transition appear show={isOpen} as={Fragment}>
      <Dialog as="div" className="relative z-50" onClose={onClose}>
        <Transition.Child
          as={Fragment}
          enter="ease-out duration-300"
          enterFrom="opacity-0"
          enterTo="opacity-100"
          leave="ease-in duration-200"
          leaveFrom="opacity-100"
          leaveTo="opacity-0"
        >
          <div className="fixed inset-0 bg-black/50" />
        </Transition.Child>

        <div className="fixed inset-0 overflow-y-auto">
          <div className="flex min-h-full items-center justify-center p-4">
            <Transition.Child
              as={Fragment}
              enter="ease-out duration-300"
              enterFrom="opacity-0 scale-95"
              enterTo="opacity-100 scale-100"
              leave="ease-in duration-200"
              leaveFrom="opacity-100 scale-100"
              leaveTo="opacity-0 scale-95"
            >
              <Dialog.Panel className="w-full max-w-4xl transform overflow-hidden rounded-2xl bg-white shadow-xl transition-all">
                {/* Header */}
                <div className="flex items-start justify-between border-b border-gray-100 p-6">
                  <div>
                    <div className="flex items-center gap-3">
                      <Dialog.Title className="text-xl font-semibold text-gray-900">
                        Order Details
                      </Dialog.Title>
                      <Badge variant={status.variant} dot>
                        {status.label}
                      </Badge>
                    </div>
                    <div className="mt-2 flex items-center gap-2">
                      <span className="text-sm text-gray-500">Order #</span>
                      <code className="rounded bg-gray-100 px-2 py-0.5 text-sm font-mono text-gray-700">
                        {order.order_number}
                      </code>
                      <button
                        onClick={copyOrderNumber}
                        className="rounded p-1 text-gray-400 hover:bg-gray-100 hover:text-gray-600"
                        title="Copy order number"
                      >
                        <Copy className="h-3.5 w-3.5" />
                      </button>
                      {copiedOrderNumber && (
                        <span className="text-xs text-green-600">Copied!</span>
                      )}
                    </div>
                  </div>
                  <div className="flex items-center gap-2">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => onPrintInvoice(order.id)}
                      leftIcon={<Printer className="h-4 w-4" />}
                    >
                      Print Invoice
                    </Button>
                    <button
                      onClick={onClose}
                      className="rounded-lg p-2 text-gray-400 hover:bg-gray-100 hover:text-gray-600"
                    >
                      <X className="h-5 w-5" />
                    </button>
                  </div>
                </div>

                <div className="grid gap-6 p-6 lg:grid-cols-3">
                  {/* Left Column - Order Info */}
                  <div className="space-y-6 lg:col-span-2">
                    {/* Order Items */}
                    <div>
                      <h3 className="mb-4 flex items-center gap-2 text-sm font-semibold uppercase tracking-wider text-gray-500">
                        <Package className="h-4 w-4" />
                        Order Items
                      </h3>
                      <div className="rounded-xl border border-gray-200">
                        {order.items.map((item, index) => (
                          <div
                            key={item.id}
                            className={cn(
                              'flex items-center gap-4 p-4',
                              index !== order.items.length - 1 && 'border-b border-gray-100'
                            )}
                          >
                            {item.product_image ? (
                              <img
                                src={item.product_image}
                                alt={item.product_name}
                                className="h-16 w-16 rounded-lg object-cover"
                              />
                            ) : (
                              <div className="flex h-16 w-16 items-center justify-center rounded-lg bg-gray-100">
                                <Package className="h-6 w-6 text-gray-400" />
                              </div>
                            )}
                            <div className="flex-1">
                              <p className="font-medium text-gray-900">{item.product_name}</p>
                              {item.variant_name && (
                                <p className="text-sm text-gray-500">{item.variant_name}</p>
                              )}
                              <p className="text-sm text-gray-500">Qty: {item.quantity}</p>
                            </div>
                            <div className="text-right">
                              <p className="font-medium text-gray-900">
                                {formatCurrency(item.total_price)}
                              </p>
                              <p className="text-sm text-gray-500">
                                {formatCurrency(item.unit_price)} each
                              </p>
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>

                    {/* Customer Notes */}
                    {order.special_instructions && (
                      <div className="rounded-xl bg-yellow-50 p-4">
                        <h3 className="mb-2 flex items-center gap-2 text-sm font-semibold text-yellow-800">
                          <MessageSquare className="h-4 w-4" />
                          Customer Notes
                        </h3>
                        <p className="text-sm text-yellow-700">{order.special_instructions}</p>
                      </div>
                    )}

                    {/* Order Timeline */}
                    <div>
                      <h3 className="mb-4 flex items-center gap-2 text-sm font-semibold uppercase tracking-wider text-gray-500">
                        <Clock className="h-4 w-4" />
                        Order Timeline
                      </h3>
                      <div className="rounded-xl bg-gray-50 p-6">
                        <Timeline
                          events={order.delivery_tracking?.tracking_events || []}
                          currentStatus={order.status}
                        />
                      </div>
                    </div>
                  </div>

                  {/* Right Column - Customer & Payment */}
                  <div className="space-y-6">
                    {/* Customer Details */}
                    <div className="rounded-xl bg-gray-50 p-5">
                      <h3 className="mb-4 flex items-center gap-2 text-sm font-semibold uppercase tracking-wider text-gray-500">
                        <User className="h-4 w-4" />
                        Customer
                      </h3>
                      <div className="space-y-3">
                        <div className="flex items-center gap-3">
                          <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary-100">
                            <span className="font-medium text-primary-700">
                              {order.delivery_address?.contact_name?.charAt(0) || 'C'}
                            </span>
                          </div>
                          <div>
                            <p className="font-medium text-gray-900">
                              {order.delivery_address?.contact_name || 'Customer'}
                            </p>
                          </div>
                        </div>
                        {order.delivery_address?.contact_phone && (
                          <a
                            href={`tel:${order.delivery_address.contact_phone}`}
                            className="flex items-center gap-2 text-sm text-primary-600 hover:text-primary-700"
                          >
                            <Phone className="h-4 w-4" />
                            {order.delivery_address.contact_phone}
                          </a>
                        )}
                      </div>
                    </div>

                    {/* Delivery Address */}
                    {order.delivery_address && (
                      <div className="rounded-xl bg-gray-50 p-5">
                        <h3 className="mb-4 flex items-center gap-2 text-sm font-semibold uppercase tracking-wider text-gray-500">
                          <MapPin className="h-4 w-4" />
                          Delivery Address
                        </h3>
                        <div className="space-y-2 text-sm">
                          <p className="font-medium text-gray-900">
                            {order.delivery_address.street_address}
                          </p>
                          {order.delivery_address.apartment && (
                            <p className="text-gray-600">{order.delivery_address.apartment}</p>
                          )}
                          <p className="text-gray-600">
                            {order.delivery_address.city}, {order.delivery_address.state}{' '}
                            {order.delivery_address.postal_code}
                          </p>
                          {order.delivery_address.delivery_instructions && (
                            <p className="mt-3 text-xs text-gray-500">
                              <span className="font-medium">Instructions:</span>{' '}
                              {order.delivery_address.delivery_instructions}
                            </p>
                          )}
                        </div>
                      </div>
                    )}

                    {/* Payment Summary */}
                    <div className="rounded-xl bg-gray-50 p-5">
                      <h3 className="mb-4 flex items-center gap-2 text-sm font-semibold uppercase tracking-wider text-gray-500">
                        <FileText className="h-4 w-4" />
                        Payment Summary
                      </h3>
                      <div className="space-y-2 text-sm">
                        <div className="flex justify-between">
                          <span className="text-gray-600">Subtotal</span>
                          <span className="font-medium">
                            {formatCurrency(order.pricing.subtotal)}
                          </span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-gray-600">Tax</span>
                          <span className="font-medium">
                            {formatCurrency(order.pricing.tax_amount)}
                          </span>
                        </div>
                        <div className="flex justify-between">
                          <span className="text-gray-600">Delivery Fee</span>
                          <span className="font-medium">
                            {formatCurrency(order.pricing.delivery_fee)}
                          </span>
                        </div>
                        {order.pricing.discount_amount > 0 && (
                          <div className="flex justify-between text-green-600">
                            <span>Discount</span>
                            <span className="font-medium">
                              -{formatCurrency(order.pricing.discount_amount)}
                            </span>
                          </div>
                        )}
                        <div className="border-t border-gray-200 pt-2">
                          <div className="flex justify-between text-base font-semibold">
                            <span className="text-gray-900">Total</span>
                            <span className="text-gray-900">
                              {formatCurrency(order.pricing.total)}
                            </span>
                          </div>
                        </div>
                        <div className="pt-2">
                          <p className="text-xs text-gray-500">
                            Payment Method:{' '}
                            <span className="font-medium capitalize">
                              {order.payment_method.replace(/_/g, ' ')}
                            </span>
                          </p>
                          <p className="text-xs text-gray-500">
                            Payment Status:{' '}
                            <span className="font-medium capitalize">{order.payment_status}</span>
                          </p>
                        </div>
                      </div>
                    </div>

                    {/* Quick Actions */}
                    <div className="space-y-2">
                      {order.status === 'pending' && (
                        <>
                          <Button
                            fullWidth
                            onClick={() => onUpdateStatus(order.id, 'confirmed')}
                          >
                            Accept Order
                          </Button>
                          <Button
                            variant="outline"
                            fullWidth
                            className="text-danger-600 hover:bg-danger-50"
                            onClick={() => onUpdateStatus(order.id, 'cancelled')}
                          >
                            Reject Order
                          </Button>
                        </>
                      )}

                      {order.status === 'confirmed' && (
                        <Button
                          fullWidth
                          onClick={() => onUpdateStatus(order.id, 'preparing')}
                        >
                          Start Preparing
                        </Button>
                      )}

                      {order.status === 'preparing' && (
                        <Button
                          fullWidth
                          onClick={() => onUpdateStatus(order.id, 'ready_for_pickup')}
                        >
                          Mark as Ready
                        </Button>
                      )}

                      {order.status === 'ready_for_pickup' && (
                        <Button
                          fullWidth
                          onClick={() => onUpdateStatus(order.id, 'out_for_delivery')}
                        >
                          Assign Delivery Partner
                        </Button>
                      )}
                    </div>
                  </div>
                </div>
              </Dialog.Panel>
            </Transition.Child>
          </div>
        </div>
      </Dialog>
    </Transition>
  );
}

export default OrderDetailModal;
