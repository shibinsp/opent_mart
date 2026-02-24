import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Search, Filter, ChevronRight } from 'lucide-react';
import { Button } from '@components/common/Button';
import { Input } from '@components/common/Input';
import { Badge } from '@components/common/Badge';
import { useOrders } from '@hooks/useOrders';
import { SkeletonCard } from '@components/common/LoadingSpinner';
import { formatCurrency, formatDate } from '@utils/format';
import { ORDER_STATUS_COLORS } from '@utils/constants';
import { cn } from '@utils/cn';

const statusFilters = [
  { value: '', label: 'All Orders' },
  { value: 'pending', label: 'Pending' },
  { value: 'confirmed', label: 'Confirmed' },
  { value: 'preparing', label: 'Preparing' },
  { value: 'out_for_delivery', label: 'Out for Delivery' },
  { value: 'delivered', label: 'Delivered' },
  { value: 'cancelled', label: 'Cancelled' },
];

export default function OrderHistoryPage() {
  const [statusFilter, setStatusFilter] = useState('');
  const { data: orders, isLoading } = useOrders({ status: statusFilter });

  return (
    <div className="mx-auto max-w-5xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <h1 className="text-3xl font-bold text-gray-900">My Orders</h1>
        <Input
          placeholder="Search orders..."
          leftIcon={<Search className="h-4 w-4" />}
          className="max-w-xs"
        />
      </div>

      {/* Filters */}
      <div className="mt-6 flex gap-2 overflow-x-auto pb-2">
        {statusFilters.map((filter) => (
          <button
            key={filter.value}
            onClick={() => setStatusFilter(filter.value)}
            className={cn(
              'whitespace-nowrap rounded-full px-4 py-2 text-sm font-medium transition-colors',
              statusFilter === filter.value
                ? 'bg-primary-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            )}
          >
            {filter.label}
          </button>
        ))}
      </div>

      {/* Orders List */}
      <div className="mt-6 space-y-4">
        {isLoading ? (
          Array.from({ length: 3 }).map((_, i) => (
            <SkeletonCard key={i} />
          ))
        ) : orders?.data?.items?.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-16 text-center">
            <div className="rounded-full bg-gray-100 p-4">
              <Filter className="h-8 w-8 text-gray-400" />
            </div>
            <h3 className="mt-4 text-lg font-medium text-gray-900">
              No orders found
            </h3>
            <p className="mt-2 text-gray-600">
              You haven't placed any orders yet.
            </p>
            <Link to="/products">
              <Button className="mt-4">Start Shopping</Button>
            </Link>
          </div>
        ) : (
          orders?.data?.items?.map((order: any) => (
            <OrderCard key={order.id} order={order} />
          ))
        )}
      </div>
    </div>
  );
}

function OrderCard({ order }: { order: any }) {
  const statusColor = ORDER_STATUS_COLORS[order.status as keyof typeof ORDER_STATUS_COLORS] || 'bg-gray-100 text-gray-800';

  return (
    <Link
      to={`/orders/${order.id}`}
      className="block rounded-xl bg-white p-6 shadow-sm ring-1 ring-gray-100 transition-shadow hover:shadow-md"
    >
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <div className="flex items-center gap-3">
            <span className="font-medium text-gray-900">
              Order #{order.order_number}
            </span>
            <Badge className={cn('text-xs', statusColor)}>
              {order.status.replace(/_/g, ' ')}
            </Badge>
          </div>
          <p className="mt-1 text-sm text-gray-500">
            {formatDate(order.created_at)}
          </p>
          <p className="mt-2 text-sm text-gray-600">{order.vendor_name}</p>
        </div>

        <div className="flex items-center gap-4">
          <div className="text-right">
            <p className="font-semibold text-gray-900">
              {formatCurrency(order.pricing?.total || 0)}
            </p>
            <p className="text-sm text-gray-500">
              {order.items?.length} {order.items?.length === 1 ? 'item' : 'items'}
            </p>
          </div>
          <ChevronRight className="h-5 w-5 text-gray-400" />
        </div>
      </div>

      {/* Preview Items */}
      <div className="mt-4 flex gap-2 border-t border-gray-100 pt-4">
        {order.items?.slice(0, 4).map((item: any) => (
          <div
            key={item.id}
            className="h-12 w-12 overflow-hidden rounded-lg bg-gray-100"
          >
            <img
              src={item.product_image || '/placeholder-product.jpg'}
              alt={item.product_name}
              className="h-full w-full object-cover"
            />
          </div>
        ))}
        {order.items?.length > 4 && (
          <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-gray-100 text-sm text-gray-600">
            +{order.items.length - 4}
          </div>
        )}
      </div>
    </Link>
  );
}
