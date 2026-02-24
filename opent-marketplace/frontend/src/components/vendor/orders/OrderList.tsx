import { useState } from 'react';
import { cn } from '@utils/cn';
import { Badge } from '@components/common/Badge';
import { Button } from '@components/common/Button';
import {
  Clock,
  Package,
  ChefHat,
  Bike,
  CheckCircle,
  XCircle,
  MapPin,
  Phone,
  MoreVertical,
  Search,
  Filter,
} from 'lucide-react';
import type { Order, OrderStatus } from '@/types/index';

type OrderTab = 'all' | 'pending' | 'preparing' | 'ready' | 'out_for_delivery';

interface OrderListProps {
  orders: Order[];
  onAcceptOrder: (orderId: string) => void;
  onRejectOrder: (orderId: string, reason: string) => void;
  onMarkReady: (orderId: string) => void;
  onAssignDelivery: (orderId: string, deliveryPartnerId: string) => void;
  onViewDetail: (order: Order) => void;
  isLoading?: boolean;
}

const tabs: { id: OrderTab; label: string; count?: number }[] = [
  { id: 'all', label: 'All Orders' },
  { id: 'pending', label: 'Pending' },
  { id: 'preparing', label: 'Preparing' },
  { id: 'ready', label: 'Ready' },
  { id: 'out_for_delivery', label: 'Out for Delivery' },
];

const statusConfig: Record<
  OrderStatus,
  { label: string; variant: 'default' | 'primary' | 'success' | 'warning' | 'danger' | 'info'; icon: React.ElementType }
> = {
  pending: { label: 'Pending', variant: 'warning', icon: Clock },
  confirmed: { label: 'Confirmed', variant: 'primary', icon: CheckCircle },
  preparing: { label: 'Preparing', variant: 'info', icon: ChefHat },
  ready_for_pickup: { label: 'Ready', variant: 'success', icon: Package },
  out_for_delivery: { label: 'Out for Delivery', variant: 'primary', icon: Bike },
  delivered: { label: 'Delivered', variant: 'success', icon: CheckCircle },
  cancelled: { label: 'Cancelled', variant: 'danger', icon: XCircle },
  refunded: { label: 'Refunded', variant: 'default', icon: XCircle },
};

function OrderCard({
  order,
  onAccept,
  onReject,
  onMarkReady,
  onAssignDelivery,
  onViewDetail,
}: {
  order: Order;
  onAccept: () => void;
  onReject: () => void;
  onMarkReady: () => void;
  onAssignDelivery: () => void;
  onViewDetail: () => void;
}) {
  const status = statusConfig[order.status];
  const formatTime = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diff = Math.floor((now.getTime() - date.getTime()) / 1000 / 60);

    if (diff < 1) return 'Just now';
    if (diff < 60) return `${diff} min ago`;
    if (diff < 1440) return `${Math.floor(diff / 60)} hours ago`;
    return date.toLocaleDateString();
  };

  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0,
    }).format(amount);
  };

  return (
    <div
      className={cn(
        'rounded-xl border bg-white p-5 transition-all hover:shadow-md',
        order.status === 'pending' && 'border-warning-200 bg-warning-50/30',
        order.status === 'preparing' && 'border-blue-200 bg-blue-50/30'
      )}
    >
      {/* Header */}
      <div className="flex items-start justify-between">
        <div className="flex items-center gap-3">
          <div className="flex h-10 w-10 items-center justify-center rounded-full bg-gray-100">
            <Package className="h-5 w-5 text-gray-600" />
          </div>
          <div>
            <p className="font-semibold text-gray-900">{order.order_number}</p>
            <p className="text-sm text-gray-500">{formatTime(order.created_at)}</p>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <Badge variant={status.variant} dot>
            {status.label}
          </Badge>
          <button
            onClick={onViewDetail}
            className="rounded-lg p-2 text-gray-400 hover:bg-gray-100 hover:text-gray-600"
          >
            <MoreVertical className="h-4 w-4" />
          </button>
        </div>
      </div>

      {/* Items Summary */}
      <div className="mt-4">
        <p className="text-sm text-gray-600">
          {order.items.length} item{order.items.length > 1 ? 's' : ''} •{' '}
          {order.items.map((item) => item.product_name).join(', ').length > 50
            ? order.items.map((item) => item.product_name).join(', ').slice(0, 50) + '...'
            : order.items.map((item) => item.product_name).join(', ')}
        </p>
      </div>

      {/* Customer Info */}
      <div className="mt-4 flex items-center gap-4 rounded-lg bg-gray-50 p-3">
        <div className="flex items-center gap-2">
          <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary-100">
            <span className="text-sm font-medium text-primary-700">
              {order.delivery_address?.contact_name?.charAt(0) || 'C'}
            </span>
          </div>
          <div>
            <p className="text-sm font-medium text-gray-900">
              {order.delivery_address?.contact_name || 'Customer'}
            </p>
          </div>
        </div>
        {order.delivery_address?.contact_phone && (
          <a
            href={`tel:${order.delivery_address.contact_phone}`}
            className="flex items-center gap-1 text-sm text-primary-600 hover:text-primary-700"
          >
            <Phone className="h-3.5 w-3.5" />
            Call
          </a>
        )}
      </div>

      {/* Delivery Address */}
      {order.delivery_address && (
        <div className="mt-3 flex items-start gap-2 text-sm text-gray-600">
          <MapPin className="mt-0.5 h-4 w-4 flex-shrink-0 text-gray-400" />
          <span className="line-clamp-2">{order.delivery_address.street_address}</span>
        </div>
      )}

      {/* Footer */}
      <div className="mt-4 flex items-center justify-between border-t border-gray-100 pt-4">
        <div>
          <p className="text-xs text-gray-500">Total Amount</p>
          <p className="text-lg font-bold text-gray-900">
            {formatCurrency(order.pricing.total)}
          </p>
        </div>

        {/* Action Buttons */}
        <div className="flex items-center gap-2">
          {order.status === 'pending' && (
            <>
              <Button variant="outline" size="sm" onClick={onReject} className="text-danger-600">
                <XCircle className="mr-1 h-4 w-4" />
                Reject
              </Button>
              <Button size="sm" onClick={onAccept}>
                <CheckCircle className="mr-1 h-4 w-4" />
                Accept
              </Button>
            </>
          )}

          {order.status === 'confirmed' && (
            <Button size="sm" onClick={() => {}}>
              <ChefHat className="mr-1 h-4 w-4" />
              Start Preparing
            </Button>
          )}

          {order.status === 'preparing' && (
            <Button size="sm" onClick={onMarkReady}>
              <Package className="mr-1 h-4 w-4" />
              Mark Ready
            </Button>
          )}

          {order.status === 'ready_for_pickup' && (
            <Button size="sm" onClick={onAssignDelivery}>
              <Bike className="mr-1 h-4 w-4" />
              Assign Delivery
            </Button>
          )}

          {order.status === 'out_for_delivery' && (
            <Button variant="outline" size="sm" onClick={onViewDetail}>
              Track Order
            </Button>
          )}
        </div>
      </div>
    </div>
  );
}

export function OrderList({
  orders,
  onAcceptOrder,
  onRejectOrder,
  onMarkReady,
  onAssignDelivery,
  onViewDetail,
  isLoading,
}: OrderListProps) {
  const [activeTab, setActiveTab] = useState<OrderTab>('all');
  const [searchQuery, setSearchQuery] = useState('');

  const filteredOrders = orders.filter((order) => {
    const matchesTab = activeTab === 'all' || order.status === activeTab;
    const matchesSearch =
      searchQuery === '' ||
      order.order_number.toLowerCase().includes(searchQuery.toLowerCase()) ||
      order.delivery_address?.contact_name?.toLowerCase().includes(searchQuery.toLowerCase());
    return matchesTab && matchesSearch;
  });

  const getTabCount = (tabId: OrderTab) => {
    if (tabId === 'all') return orders.length;
    return orders.filter((order) => order.status === tabId).length;
  };

  if (isLoading) {
    return (
      <div className="space-y-4">
        {[1, 2, 3].map((i) => (
          <div key={i} className="h-48 animate-pulse rounded-xl bg-gray-100" />
        ))}
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Filter Tabs */}
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex gap-1 overflow-x-auto pb-2 sm:pb-0">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={cn(
                'whitespace-nowrap rounded-lg px-4 py-2 text-sm font-medium transition-colors',
                activeTab === tab.id
                  ? 'bg-primary-100 text-primary-700'
                  : 'text-gray-600 hover:bg-gray-100'
              )}
            >
              {tab.label}
              <span
                className={cn(
                  'ml-2 rounded-full px-2 py-0.5 text-xs',
                  activeTab === tab.id
                    ? 'bg-primary-200 text-primary-800'
                    : 'bg-gray-200 text-gray-700'
                )}
              >
                {getTabCount(tab.id)}
              </span>
            </button>
          ))}
        </div>

        {/* Search */}
        <div className="flex items-center gap-2">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400" />
            <input
              type="text"
              placeholder="Search orders..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="h-10 w-full rounded-lg border border-gray-300 pl-10 pr-4 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20 sm:w-64"
            />
          </div>
          <Button variant="outline" size="sm" className="h-10 px-3">
            <Filter className="h-4 w-4" />
          </Button>
        </div>
      </div>

      {/* Orders Grid */}
      {filteredOrders.length > 0 ? (
        <div className="grid gap-4 lg:grid-cols-2">
          {filteredOrders.map((order) => (
            <OrderCard
              key={order.id}
              order={order}
              onAccept={() => onAcceptOrder(order.id)}
              onReject={() => onRejectOrder(order.id, 'Vendor rejected')}
              onMarkReady={() => onMarkReady(order.id)}
              onAssignDelivery={() => onAssignDelivery(order.id, '')}
              onViewDetail={() => onViewDetail(order)}
            />
          ))}
        </div>
      ) : (
        <div className="flex flex-col items-center justify-center rounded-xl border border-dashed border-gray-300 bg-gray-50 py-16">
          <Package className="h-12 w-12 text-gray-400" />
          <h3 className="mt-4 text-lg font-medium text-gray-900">No orders found</h3>
          <p className="mt-1 text-sm text-gray-500">
            {searchQuery
              ? 'Try adjusting your search or filters'
              : 'Orders will appear here when customers place them'}
          </p>
        </div>
      )}
    </div>
  );
}

export default OrderList;
