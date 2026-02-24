import { useState } from 'react';
import { cn } from '@utils/cn';
import { Badge } from '@components/common/Badge';
import { Button } from '@components/common/Button';
import {
  AlertTriangle,
  PackageX,
  Clock,
  TrendingDown,
  Plus,
  ArrowRight,
  RefreshCw,
  Calendar,
  AlertCircle,
} from 'lucide-react';
import type { Product } from '@/types/index';

interface StockAlertsProps {
  lowStockProducts: Product[];
  outOfStockProducts: Product[];
  expiringProducts?: ExpiringProduct[];
  onRestock: (productId: string, quantity: number) => void;
  onViewProduct: (productId: string) => void;
}

interface ExpiringProduct {
  id: string;
  name: string;
  image_url?: string;
  expiry_date: string;
  days_until_expiry: number;
  quantity: number;
  batch_number?: string;
}

type AlertTab = 'low_stock' | 'out_of_stock' | 'expiring';

function LowStockItem({
  product,
  onRestock,
  onView,
}: {
  product: Product;
  onRestock: (quantity: number) => void;
  onView: () => void;
}) {
  const [restockQuantity, setRestockQuantity] = useState(10);
  const stockPercentage = Math.min(100, (product.quantity_available / 20) * 100);

  return (
    <div className="flex items-center gap-4 rounded-lg border border-warning-200 bg-warning-50/50 p-4">
      {product.images[0] ? (
        <img
          src={product.images[0].url}
          alt={product.name}
          className="h-14 w-14 rounded-lg object-cover"
        />
      ) : (
        <div className="flex h-14 w-14 items-center justify-center rounded-lg bg-warning-100">
          <AlertTriangle className="h-6 w-6 text-warning-600" />
        </div>
      )}

      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2">
          <h4 className="truncate font-medium text-gray-900">{product.name}</h4>
          <Badge variant="warning" size="sm">
            Low Stock
          </Badge>
        </div>
        <div className="mt-1 flex items-center gap-4">
          <div className="flex-1">
            <div className="flex items-center justify-between text-xs">
              <span className="text-gray-600">{product.quantity_available} units left</span>
              <span className="text-warning-600 font-medium">Restock soon</span>
            </div>
            <div className="mt-1 h-2 w-full rounded-full bg-gray-200">
              <div
                className={cn(
                  'h-2 rounded-full transition-all',
                  stockPercentage < 20 ? 'bg-red-500' : 'bg-warning-500'
                )}
                style={{ width: `${stockPercentage}%` }}
              />
            </div>
          </div>
        </div>
      </div>

      <div className="flex items-center gap-2">
        <input
          type="number"
          min="1"
          value={restockQuantity}
          onChange={(e) => setRestockQuantity(parseInt(e.target.value) || 0)}
          className="h-9 w-20 rounded-lg border border-gray-300 px-2 text-center text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
        />
        <Button size="sm" onClick={() => onRestock(restockQuantity)}>
          <Plus className="mr-1 h-4 w-4" />
          Restock
        </Button>
        <button
          onClick={onView}
          className="rounded-lg p-2 text-gray-400 hover:bg-gray-100 hover:text-gray-600"
        >
          <ArrowRight className="h-4 w-4" />
        </button>
      </div>
    </div>
  );
}

function OutOfStockItem({
  product,
  onRestock,
  onView,
}: {
  product: Product;
  onRestock: (quantity: number) => void;
  onView: () => void;
}) {
  const [restockQuantity, setRestockQuantity] = useState(20);

  return (
    <div className="flex items-center gap-4 rounded-lg border border-danger-200 bg-danger-50/50 p-4">
      {product.images[0] ? (
        <img
          src={product.images[0].url}
          alt={product.name}
          className="h-14 w-14 rounded-lg object-cover opacity-70"
        />
      ) : (
        <div className="flex h-14 w-14 items-center justify-center rounded-lg bg-danger-100">
          <PackageX className="h-6 w-6 text-danger-600" />
        </div>
      )}

      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2">
          <h4 className="truncate font-medium text-gray-900">{product.name}</h4>
          <Badge variant="danger" size="sm">
            Out of Stock
          </Badge>
        </div>
        <p className="mt-1 text-sm text-danger-600">
          Product is not available for customers
        </p>
      </div>

      <div className="flex items-center gap-2">
        <input
          type="number"
          min="1"
          value={restockQuantity}
          onChange={(e) => setRestockQuantity(parseInt(e.target.value) || 0)}
          className="h-9 w-20 rounded-lg border border-gray-300 px-2 text-center text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
        />
        <Button size="sm" onClick={() => onRestock(restockQuantity)}>
          <RefreshCw className="mr-1 h-4 w-4" />
          Restock
        </Button>
        <button
          onClick={onView}
          className="rounded-lg p-2 text-gray-400 hover:bg-gray-100 hover:text-gray-600"
        >
          <ArrowRight className="h-4 w-4" />
        </button>
      </div>
    </div>
  );
}

function ExpiringItem({
  product,
  onRestock,
  onView,
}: {
  product: ExpiringProduct;
  onRestock: () => void;
  onView: () => void;
}) {
  const isCritical = product.days_until_expiry <= 2;

  return (
    <div
      className={cn(
        'flex items-center gap-4 rounded-lg border p-4',
        isCritical
          ? 'border-danger-200 bg-danger-50/50'
          : 'border-warning-200 bg-warning-50/50'
      )}
    >
      {product.image_url ? (
        <img
          src={product.image_url}
          alt={product.name}
          className="h-14 w-14 rounded-lg object-cover"
        />
      ) : (
        <div
          className={cn(
            'flex h-14 w-14 items-center justify-center rounded-lg',
            isCritical ? 'bg-danger-100' : 'bg-warning-100'
          )}
        >
          <Calendar
            className={cn('h-6 w-6', isCritical ? 'text-danger-600' : 'text-warning-600')}
          />
        </div>
      )}

      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2">
          <h4 className="truncate font-medium text-gray-900">{product.name}</h4>
          <Badge variant={isCritical ? 'danger' : 'warning'} size="sm">
            {isCritical ? 'Expiring Today' : `Expires in ${product.days_until_expiry} days`}
          </Badge>
        </div>
        <div className="mt-1 flex items-center gap-4 text-sm text-gray-600">
          <span>Qty: {product.quantity}</span>
          {product.batch_number && <span>Batch: {product.batch_number}</span>}
          <span>Expiry: {new Date(product.expiry_date).toLocaleDateString()}</span>
        </div>
      </div>

      <div className="flex items-center gap-2">
        <Button
          size="sm"
          variant={isCritical ? 'danger' : 'outline'}
          onClick={onRestock}
        >
          Mark Used
        </Button>
        <button
          onClick={onView}
          className="rounded-lg p-2 text-gray-400 hover:bg-gray-100 hover:text-gray-600"
        >
          <ArrowRight className="h-4 w-4" />
        </button>
      </div>
    </div>
  );
}

export function StockAlerts({
  lowStockProducts,
  outOfStockProducts,
  expiringProducts = [],
  onRestock,
  onViewProduct,
}: StockAlertsProps) {
  const [activeTab, setActiveTab] = useState<AlertTab>('low_stock');

  const tabs: { id: AlertTab; label: string; count: number; icon: React.ElementType }[] = [
    {
      id: 'low_stock',
      label: 'Low Stock',
      count: lowStockProducts.length,
      icon: TrendingDown,
    },
    {
      id: 'out_of_stock',
      label: 'Out of Stock',
      count: outOfStockProducts.length,
      icon: PackageX,
    },
    {
      id: 'expiring',
      label: 'Expiring Soon',
      count: expiringProducts.length,
      icon: Clock,
    },
  ];

  return (
    <div className="rounded-xl bg-white shadow-sm ring-1 ring-gray-100">
      {/* Header */}
      <div className="border-b border-gray-100 p-6">
        <div className="flex items-center justify-between">
          <div>
            <h2 className="text-lg font-semibold text-gray-900">Stock Alerts</h2>
            <p className="mt-1 text-sm text-gray-500">
              Manage your inventory and avoid stockouts
            </p>
          </div>
          <div className="flex h-12 w-12 items-center justify-center rounded-full bg-warning-100">
            <AlertCircle className="h-6 w-6 text-warning-600" />
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="border-b border-gray-100">
        <div className="flex">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={cn(
                  'flex flex-1 items-center justify-center gap-2 border-b-2 px-4 py-3 text-sm font-medium transition-colors',
                  activeTab === tab.id
                    ? 'border-primary-500 text-primary-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                )}
              >
                <Icon className="h-4 w-4" />
                <span className="hidden sm:inline">{tab.label}</span>
                <span
                  className={cn(
                    'rounded-full px-2 py-0.5 text-xs',
                    activeTab === tab.id
                      ? 'bg-primary-100 text-primary-700'
                      : 'bg-gray-100 text-gray-600'
                  )}
                >
                  {tab.count}
                </span>
              </button>
            );
          })}
        </div>
      </div>

      {/* Content */}
      <div className="p-6">
        {activeTab === 'low_stock' && (
          <div className="space-y-3">
            {lowStockProducts.length > 0 ? (
              lowStockProducts.map((product) => (
                <LowStockItem
                  key={product.id}
                  product={product}
                  onRestock={(quantity) => onRestock(product.id, quantity)}
                  onView={() => onViewProduct(product.id)}
                />
              ))
            ) : (
              <div className="py-8 text-center">
                <TrendingDown className="mx-auto h-12 w-12 text-gray-300" />
                <h3 className="mt-4 text-lg font-medium text-gray-900">All stocked up!</h3>
                <p className="mt-1 text-sm text-gray-500">
                  No products are running low on stock
                </p>
              </div>
            )}
          </div>
        )}

        {activeTab === 'out_of_stock' && (
          <div className="space-y-3">
            {outOfStockProducts.length > 0 ? (
              outOfStockProducts.map((product) => (
                <OutOfStockItem
                  key={product.id}
                  product={product}
                  onRestock={(quantity) => onRestock(product.id, quantity)}
                  onView={() => onViewProduct(product.id)}
                />
              ))
            ) : (
              <div className="py-8 text-center">
                <PackageX className="mx-auto h-12 w-12 text-gray-300" />
                <h3 className="mt-4 text-lg font-medium text-gray-900">Great job!</h3>
                <p className="mt-1 text-sm text-gray-500">
                  No products are currently out of stock
                </p>
              </div>
            )}
          </div>
        )}

        {activeTab === 'expiring' && (
          <div className="space-y-3">
            {expiringProducts.length > 0 ? (
              expiringProducts.map((product) => (
                <ExpiringItem
                  key={product.id}
                  product={product}
                  onRestock={() => onRestock(product.id, -product.quantity)}
                  onView={() => onViewProduct(product.id)}
                />
              ))
            ) : (
              <div className="py-8 text-center">
                <Calendar className="mx-auto h-12 w-12 text-gray-300" />
                <h3 className="mt-4 text-lg font-medium text-gray-900">No expiring items</h3>
                <p className="mt-1 text-sm text-gray-500">
                  No products are expiring in the next 7 days
                </p>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="border-t border-gray-100 p-4">
        <Button variant="outline" fullWidth>
          View All Inventory
        </Button>
      </div>
    </div>
  );
}

export default StockAlerts;
