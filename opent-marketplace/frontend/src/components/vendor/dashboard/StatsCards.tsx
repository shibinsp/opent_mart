import { cn } from '@utils/cn';
import {
  ShoppingBag,
  IndianRupee,
  Clock,
  AlertTriangle,
  Star,
  TrendingUp,
  TrendingDown,
  Package,
} from 'lucide-react';

interface StatCardProps {
  title: string;
  value: string | number;
  icon: React.ElementType;
  trend?: {
    value: number;
    isPositive: boolean;
    label: string;
  };
  variant?: 'default' | 'warning' | 'danger' | 'success';
  className?: string;
}

const variantStyles = {
  default: {
    bg: 'bg-white',
    iconBg: 'bg-primary-100',
    iconColor: 'text-primary-600',
  },
  warning: {
    bg: 'bg-white',
    iconBg: 'bg-warning-100',
    iconColor: 'text-warning-600',
  },
  danger: {
    bg: 'bg-white',
    iconBg: 'bg-danger-100',
    iconColor: 'text-danger-600',
  },
  success: {
    bg: 'bg-white',
    iconBg: 'bg-success-100',
    iconColor: 'text-success-600',
  },
};

function StatCard({
  title,
  value,
  icon: Icon,
  trend,
  variant = 'default',
  className,
}: StatCardProps) {
  const styles = variantStyles[variant];

  return (
    <div
      className={cn(
        'rounded-xl p-6 shadow-sm ring-1 ring-gray-100 transition-shadow hover:shadow-md',
        styles.bg,
        className
      )}
    >
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm font-medium text-gray-500">{title}</p>
          <p className="mt-2 text-2xl font-bold text-gray-900">{value}</p>
        </div>
        <div
          className={cn(
            'flex h-12 w-12 items-center justify-center rounded-lg',
            styles.iconBg
          )}
        >
          <Icon className={cn('h-6 w-6', styles.iconColor)} />
        </div>
      </div>

      {trend && (
        <div className="mt-4 flex items-center gap-2">
          <div
            className={cn(
              'flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-medium',
              trend.isPositive
                ? 'bg-green-100 text-green-700'
                : 'bg-red-100 text-red-700'
            )}
          >
            {trend.isPositive ? (
              <TrendingUp className="h-3 w-3" />
            ) : (
              <TrendingDown className="h-3 w-3" />
            )}
            <span>{trend.value}%</span>
          </div>
          <span className="text-xs text-gray-500">{trend.label}</span>
        </div>
      )}
    </div>
  );
}

interface StatsCardsProps {
  todayOrders: number;
  todayRevenue: number;
  pendingOrders: number;
  lowStockCount: number;
  rating: number;
  ratingChange?: number;
  revenueTrend?: { value: number; isPositive: boolean };
  ordersTrend?: { value: number; isPositive: boolean };
}

export function StatsCards({
  todayOrders,
  todayRevenue,
  pendingOrders,
  lowStockCount,
  rating: _rating,
  ratingChange = 0,
  revenueTrend,
  ordersTrend,
}: StatsCardsProps) {
  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0,
    }).format(amount);
  };

  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5">
      {/* Today's Orders */}
      <StatCard
        title="Today's Orders"
        value={todayOrders}
        icon={ShoppingBag}
        trend={
          ordersTrend && {
            value: ordersTrend.value,
            isPositive: ordersTrend.isPositive,
            label: 'vs yesterday',
          }
        }
        variant="default"
      />

      {/* Today's Revenue */}
      <StatCard
        title="Today's Revenue"
        value={formatCurrency(todayRevenue)}
        icon={IndianRupee}
        trend={
          revenueTrend && {
            value: revenueTrend.value,
            isPositive: revenueTrend.isPositive,
            label: 'vs yesterday',
          }
        }
        variant="success"
      />

      {/* Pending Orders */}
      <StatCard
        title="Pending Orders"
        value={pendingOrders}
        icon={Clock}
        variant={pendingOrders > 5 ? 'warning' : 'default'}
      />

      {/* Low Stock Alerts */}
      <StatCard
        title="Low Stock Items"
        value={lowStockCount}
        icon={AlertTriangle}
        variant={lowStockCount > 0 ? 'warning' : 'default'}
      />

      {/* Rating Summary */}
      <StatCard
        title="Store Rating"
        value={rating.toFixed(1)}
        icon={Star}
        trend={
          ratingChange !== 0
            ? {
                value: Math.abs(ratingChange),
                isPositive: ratingChange > 0,
                label: 'vs last week',
              }
            : undefined
        }
        variant="success"
      />
    </div>
  );
}

// Extended stats for detailed dashboard view
interface ExtendedStatsCardsProps extends StatsCardsProps {
  totalProducts: number;
  outOfStockCount: number;
  avgPreparationTime: number;
  completionRate: number;
}

export function ExtendedStatsCards({
  todayOrders,
  todayRevenue,
  pendingOrders,
  lowStockCount,
  rating,
  totalProducts,
  outOfStockCount,
  avgPreparationTime: _avgPreparationTime,
  completionRate: _completionRate,
}: ExtendedStatsCardsProps) {
  const formatCurrency = (amount: number) => {
    return new Intl.NumberFormat('en-IN', {
      style: 'currency',
      currency: 'INR',
      maximumFractionDigits: 0,
    }).format(amount);
  };

  return (
    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
      {/* Revenue Card */}
      <div className="rounded-xl bg-gradient-to-br from-primary-500 to-primary-600 p-6 text-white shadow-lg">
        <div className="flex items-start justify-between">
          <div>
            <p className="text-sm font-medium text-primary-100">Today's Revenue</p>
            <p className="mt-2 text-3xl font-bold">{formatCurrency(todayRevenue)}</p>
          </div>
          <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-white/20">
            <IndianRupee className="h-6 w-6 text-white" />
          </div>
        </div>
        <div className="mt-4 flex items-center gap-2">
          <TrendingUp className="h-4 w-4 text-primary-200" />
          <span className="text-sm text-primary-100">+12% from yesterday</span>
        </div>
      </div>

      {/* Orders Card */}
      <div className="rounded-xl bg-white p-6 shadow-sm ring-1 ring-gray-100">
        <div className="flex items-start justify-between">
          <div>
            <p className="text-sm font-medium text-gray-500">Today's Orders</p>
            <p className="mt-2 text-3xl font-bold text-gray-900">{todayOrders}</p>
          </div>
          <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-blue-100">
            <ShoppingBag className="h-6 w-6 text-blue-600" />
          </div>
        </div>
        <div className="mt-4 flex items-center gap-2">
          <div className="flex items-center gap-1 rounded-full bg-green-100 px-2 py-0.5 text-xs font-medium text-green-700">
            <TrendingUp className="h-3 w-3" />
            <span>+8%</span>
          </div>
          <span className="text-xs text-gray-500">vs yesterday</span>
        </div>
      </div>

      {/* Pending Orders Card */}
      <div
        className={cn(
          'rounded-xl p-6 shadow-sm ring-1',
          pendingOrders > 5
            ? 'bg-warning-50 ring-warning-200'
            : 'bg-white ring-gray-100'
        )}
      >
        <div className="flex items-start justify-between">
          <div>
            <p
              className={cn(
                'text-sm font-medium',
                pendingOrders > 5 ? 'text-warning-700' : 'text-gray-500'
              )}
            >
              Pending Orders
            </p>
            <p
              className={cn(
                'mt-2 text-3xl font-bold',
                pendingOrders > 5 ? 'text-warning-900' : 'text-gray-900'
              )}
            >
              {pendingOrders}
            </p>
          </div>
          <div
            className={cn(
              'flex h-12 w-12 items-center justify-center rounded-lg',
              pendingOrders > 5 ? 'bg-warning-200' : 'bg-orange-100'
            )}
          >
            <Clock
              className={cn(
                'h-6 w-6',
                pendingOrders > 5 ? 'text-warning-700' : 'text-orange-600'
              )}
            />
          </div>
        </div>
        <div className="mt-4">
          <span
            className={cn(
              'text-xs',
              pendingOrders > 5 ? 'text-warning-700' : 'text-gray-500'
            )}
          >
            {pendingOrders > 5 ? 'Needs attention!' : 'On track'}
          </span>
        </div>
      </div>

      {/* Stock Status Card */}
      <div className="rounded-xl bg-white p-6 shadow-sm ring-1 ring-gray-100">
        <div className="flex items-start justify-between">
          <div>
            <p className="text-sm font-medium text-gray-500">Stock Status</p>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="text-2xl font-bold text-gray-900">
                {totalProducts - outOfStockCount}
              </span>
              <span className="text-sm text-gray-500">/ {totalProducts}</span>
            </div>
          </div>
          <div className="flex h-12 w-12 items-center justify-center rounded-lg bg-purple-100">
            <Package className="h-6 w-6 text-purple-600" />
          </div>
        </div>
        <div className="mt-4 flex items-center gap-3">
          {lowStockCount > 0 && (
            <div className="flex items-center gap-1 text-xs text-warning-600">
              <AlertTriangle className="h-3 w-3" />
              <span>{lowStockCount} low stock</span>
            </div>
          )}
          {outOfStockCount > 0 && (
            <div className="flex items-center gap-1 text-xs text-danger-600">
              <AlertTriangle className="h-3 w-3" />
              <span>{outOfStockCount} out of stock</span>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

export default StatsCards;
