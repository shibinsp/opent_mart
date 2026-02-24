import { useState } from 'react';
import { Link } from 'react-router-dom';
import {
  VendorSidebar,
  ExtendedStatsCards,
  OrderList,
  OrderDetailModal,
  StockAlerts,
  SalesChart,
} from '@components/vendor';
import { Button } from '@components/common/Button';
import { ArrowRight, Package, TrendingUp, AlertCircle } from 'lucide-react';
import type { Order, Product } from '@types/index';

// Mock data
const mockVendor = {
  name: "Fresh Mart",
  avatar: undefined,
  isOnline: true,
};

const mockOrders: Order[] = [
  {
    id: '1',
    order_number: 'ORD-001',
    user_id: 'u1',
    vendor_id: 'v1',
    vendor_name: 'Fresh Mart',
    status: 'pending',
    payment_status: 'completed',
    payment_method: 'upi',
    delivery_type: 'delivery',
    items: [
      {
        id: 'i1',
        order_id: '1',
        product_id: 'p1',
        product_name: 'Organic Bananas',
        quantity: 2,
        unit_price: 60,
        total_price: 120,
        tax_amount: 0,
        discount_amount: 0,
      },
      {
        id: 'i2',
        order_id: '1',
        product_id: 'p2',
        product_name: 'Fresh Milk 1L',
        quantity: 1,
        unit_price: 80,
        total_price: 80,
        tax_amount: 0,
        discount_amount: 0,
      },
    ],
    pricing: {
      subtotal: 200,
      tax_amount: 10,
      delivery_fee: 30,
      platform_fee: 5,
      discount_amount: 0,
      tip_amount: 0,
      total: 245,
      currency: 'INR',
    },
    delivery_address: {
      id: 'a1',
      user_id: 'u1',
      type: 'home',
      street_address: '123 Main Street, Koramangala',
      city: 'Bangalore',
      state: 'Karnataka',
      postal_code: '560034',
      country: 'India',
      contact_name: 'John Doe',
      contact_phone: '+91 98765 43210',
      is_default: true,
    },
    created_at: new Date(Date.now() - 1000 * 60 * 5).toISOString(),
    updated_at: new Date().toISOString(),
  },
  {
    id: '2',
    order_number: 'ORD-002',
    user_id: 'u2',
    vendor_id: 'v1',
    vendor_name: 'Fresh Mart',
    status: 'preparing',
    payment_status: 'completed',
    payment_method: 'cash_on_delivery',
    delivery_type: 'delivery',
    items: [
      {
        id: 'i3',
        order_id: '2',
        product_id: 'p3',
        product_name: 'Sourdough Bread',
        quantity: 1,
        unit_price: 150,
        total_price: 150,
        tax_amount: 0,
        discount_amount: 0,
      },
    ],
    pricing: {
      subtotal: 150,
      tax_amount: 7.5,
      delivery_fee: 30,
      platform_fee: 5,
      discount_amount: 0,
      tip_amount: 10,
      total: 202.5,
      currency: 'INR',
    },
    delivery_address: {
      id: 'a2',
      user_id: 'u2',
      type: 'work',
      street_address: '456 Tech Park, Whitefield',
      city: 'Bangalore',
      state: 'Karnataka',
      postal_code: '560066',
      country: 'India',
      contact_name: 'Jane Smith',
      contact_phone: '+91 98765 43211',
      is_default: false,
    },
    created_at: new Date(Date.now() - 1000 * 60 * 15).toISOString(),
    updated_at: new Date().toISOString(),
  },
  {
    id: '3',
    order_number: 'ORD-003',
    user_id: 'u3',
    vendor_id: 'v1',
    vendor_name: 'Fresh Mart',
    status: 'out_for_delivery',
    payment_status: 'completed',
    payment_method: 'credit_card',
    delivery_type: 'delivery',
    items: [
      {
        id: 'i4',
        order_id: '3',
        product_id: 'p4',
        product_name: 'Vegetable Box',
        quantity: 1,
        unit_price: 450,
        total_price: 450,
        tax_amount: 0,
        discount_amount: 50,
      },
    ],
    pricing: {
      subtotal: 450,
      tax_amount: 22.5,
      delivery_fee: 0,
      platform_fee: 5,
      discount_amount: 50,
      tip_amount: 0,
      total: 427.5,
      currency: 'INR',
    },
    delivery_address: {
      id: 'a3',
      user_id: 'u3',
      type: 'home',
      street_address: '789 Residency Road',
      city: 'Bangalore',
      state: 'Karnataka',
      postal_code: '560025',
      country: 'India',
      contact_name: 'Bob Johnson',
      contact_phone: '+91 98765 43212',
      is_default: true,
    },
    delivery_tracking: {
      tracking_events: [
        {
          status: 'confirmed',
          description: 'Order confirmed by vendor',
          timestamp: new Date(Date.now() - 1000 * 60 * 60).toISOString(),
        },
        {
          status: 'preparing',
          description: 'Order is being prepared',
          timestamp: new Date(Date.now() - 1000 * 60 * 45).toISOString(),
        },
        {
          status: 'out_for_delivery',
          description: 'Out for delivery',
          timestamp: new Date(Date.now() - 1000 * 60 * 15).toISOString(),
        },
      ],
    },
    created_at: new Date(Date.now() - 1000 * 60 * 60).toISOString(),
    updated_at: new Date().toISOString(),
  },
];

const mockProducts: Product[] = [
  {
    id: '1',
    vendor_id: 'v1',
    name: 'Organic Bananas',
    slug: 'organic-bananas',
    description: 'Fresh organic bananas from local farms',
    category_id: 'c1',
    status: 'active',
    base_price: 60,
    sale_price: 55,
    quantity_available: 45,
    quantity_sold: 120,
    unit: 'dozen',
    images: [],
    attributes: [],
    tags: ['organic', 'fruit'],
    is_featured: true,
    rating: 4.5,
    review_count: 23,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
  },
  {
    id: '2',
    vendor_id: 'v1',
    name: 'Fresh Milk 1L',
    slug: 'fresh-milk-1l',
    description: 'Farm fresh cow milk',
    category_id: 'c2',
    status: 'active',
    base_price: 80,
    quantity_available: 3,
    quantity_sold: 500,
    unit: 'liter',
    images: [],
    attributes: [],
    tags: ['dairy', 'fresh'],
    is_featured: false,
    rating: 4.8,
    review_count: 45,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
  },
  {
    id: '3',
    vendor_id: 'v1',
    name: 'Sourdough Bread',
    slug: 'sourdough-bread',
    description: 'Artisan sourdough bread',
    category_id: 'c3',
    status: 'out_of_stock',
    base_price: 150,
    quantity_available: 0,
    quantity_sold: 89,
    unit: 'piece',
    images: [],
    attributes: [],
    tags: ['bakery', 'artisan'],
    is_featured: true,
    rating: 4.7,
    review_count: 18,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
  },
];

const mockSalesData = [
  { date: '2024-01-01', revenue: 12000, orders: 45, customers: 38 },
  { date: '2024-01-02', revenue: 15000, orders: 52, customers: 45 },
  { date: '2024-01-03', revenue: 11000, orders: 38, customers: 32 },
  { date: '2024-01-04', revenue: 18000, orders: 65, customers: 55 },
  { date: '2024-01-05', revenue: 22000, orders: 78, customers: 68 },
  { date: '2024-01-06', revenue: 25000, orders: 85, customers: 72 },
  { date: '2024-01-07', revenue: 20000, orders: 70, customers: 60 },
];

const mockTopProducts = [
  { id: '1', name: 'Organic Bananas', total_sold: 120, revenue: 7200 },
  { id: '2', name: 'Fresh Milk 1L', total_sold: 500, revenue: 40000 },
  { id: '3', name: 'Sourdough Bread', total_sold: 89, revenue: 13350 },
  { id: '4', name: 'Vegetable Box', total_sold: 45, revenue: 20250 },
  { id: '5', name: 'Free Range Eggs', total_sold: 200, revenue: 8000 },
];

export default function VendorDashboard() {
  const [isOnline, setIsOnline] = useState(mockVendor.isOnline);
  const [selectedOrder, setSelectedOrder] = useState<Order | null>(null);
  const [isOrderModalOpen, setIsOrderModalOpen] = useState(false);

  const handleViewOrderDetail = (order: Order) => {
    setSelectedOrder(order);
    setIsOrderModalOpen(true);
  };

  const handleAcceptOrder = (orderId: string) => {
    console.log('Accept order:', orderId);
  };

  const handleRejectOrder = (orderId: string, reason: string) => {
    console.log('Reject order:', orderId, reason);
  };

  const handleMarkReady = (orderId: string) => {
    console.log('Mark ready:', orderId);
  };

  const handleAssignDelivery = (orderId: string, partnerId: string) => {
    console.log('Assign delivery:', orderId, partnerId);
  };

  const handleRestock = (productId: string, quantity: number) => {
    console.log('Restock:', productId, quantity);
  };

  const handleViewProduct = (productId: string) => {
    console.log('View product:', productId);
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Sidebar */}
      <VendorSidebar
        vendorName={mockVendor.name}
        vendorAvatar={mockVendor.avatar}
        isOnline={isOnline}
        onToggleOnline={setIsOnline}
      />

      {/* Main Content */}
      <main className="lg:ml-72">
        <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
          {/* Header */}
          <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
              <p className="mt-1 text-gray-600">
                Welcome back! Here's what's happening with your store today.
              </p>
            </div>
            <div className="flex gap-3">
              <Link to="/vendor/products">
                <Button variant="outline">Manage Products</Button>
              </Link>
              <Link to="/vendor/orders">
                <Button>View All Orders</Button>
              </Link>
            </div>
          </div>

          {/* Stats Cards */}
          <div className="mt-8">
            <ExtendedStatsCards
              todayOrders={12}
              todayRevenue={15420}
              pendingOrders={5}
              lowStockCount={3}
              rating={4.8}
              totalProducts={45}
              outOfStockCount={2}
              avgPreparationTime={25}
              completionRate={98}
            />
          </div>

          {/* Main Grid */}
          <div className="mt-8 grid gap-8 lg:grid-cols-3">
            {/* Orders Section */}
            <div className="lg:col-span-2">
              <div className="rounded-xl bg-white p-6 shadow-sm ring-1 ring-gray-100">
                <div className="mb-6 flex items-center justify-between">
                  <div>
                    <h2 className="text-lg font-semibold text-gray-900">Recent Orders</h2>
                    <p className="text-sm text-gray-500">
                      Manage and track your incoming orders
                    </p>
                  </div>
                  <Link
                    to="/vendor/orders"
                    className="flex items-center gap-1 text-sm font-medium text-primary-600 hover:text-primary-700"
                  >
                    View All
                    <ArrowRight className="h-4 w-4" />
                  </Link>
                </div>
                <OrderList
                  orders={mockOrders}
                  onAcceptOrder={handleAcceptOrder}
                  onRejectOrder={handleRejectOrder}
                  onMarkReady={handleMarkReady}
                  onAssignDelivery={handleAssignDelivery}
                  onViewDetail={handleViewOrderDetail}
                />
              </div>
            </div>

            {/* Right Column */}
            <div className="space-y-6">
              {/* Stock Alerts */}
              <StockAlerts
                lowStockProducts={mockProducts.filter((p) => p.quantity_available <= 5 && p.quantity_available > 0)}
                outOfStockProducts={mockProducts.filter((p) => p.quantity_available === 0)}
                onRestock={handleRestock}
                onViewProduct={handleViewProduct}
              />

              {/* Quick Actions */}
              <div className="rounded-xl bg-white p-6 shadow-sm ring-1 ring-gray-100">
                <h3 className="text-lg font-semibold text-gray-900">Quick Actions</h3>
                <div className="mt-4 space-y-3">
                  <Link
                    to="/vendor/products/new"
                    className="flex items-center gap-3 rounded-lg border border-gray-200 p-3 transition-colors hover:bg-gray-50"
                  >
                    <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary-100">
                      <Package className="h-5 w-5 text-primary-600" />
                    </div>
                    <div className="flex-1">
                      <p className="font-medium text-gray-900">Add New Product</p>
                      <p className="text-xs text-gray-500">Expand your catalog</p>
                    </div>
                    <ArrowRight className="h-4 w-4 text-gray-400" />
                  </Link>

                  <Link
                    to="/vendor/analytics"
                    className="flex items-center gap-3 rounded-lg border border-gray-200 p-3 transition-colors hover:bg-gray-50"
                  >
                    <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-green-100">
                      <TrendingUp className="h-5 w-5 text-green-600" />
                    </div>
                    <div className="flex-1">
                      <p className="font-medium text-gray-900">View Analytics</p>
                      <p className="text-xs text-gray-500">Track your performance</p>
                    </div>
                    <ArrowRight className="h-4 w-4 text-gray-400" />
                  </Link>
                </div>
              </div>
            </div>
          </div>

          {/* Sales Chart */}
          <div className="mt-8">
            <SalesChart
              data={mockSalesData}
              topProducts={mockTopProducts}
            />
          </div>
        </div>
      </main>

      {/* Order Detail Modal */}
      <OrderDetailModal
        order={selectedOrder}
        isOpen={isOrderModalOpen}
        onClose={() => setIsOrderModalOpen(false)}
        onPrintInvoice={(orderId) => console.log('Print invoice:', orderId)}
        onUpdateStatus={(orderId, status) => console.log('Update status:', orderId, status)}
      />
    </div>
  );
}
