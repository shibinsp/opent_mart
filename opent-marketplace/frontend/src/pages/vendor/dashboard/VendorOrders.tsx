import { useState } from 'react';
import { VendorSidebar, OrderList, OrderDetailModal } from '@components/vendor';
import type { Order, OrderStatus } from '@types/index';

// Mock orders data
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
  {
    id: '4',
    order_number: 'ORD-004',
    user_id: 'u4',
    vendor_id: 'v1',
    vendor_name: 'Fresh Mart',
    status: 'ready_for_pickup',
    payment_status: 'completed',
    payment_method: 'upi',
    delivery_type: 'pickup',
    items: [
      {
        id: 'i5',
        order_id: '4',
        product_id: 'p5',
        product_name: 'Free Range Eggs',
        quantity: 2,
        unit_price: 120,
        total_price: 240,
        tax_amount: 0,
        discount_amount: 0,
      },
    ],
    pricing: {
      subtotal: 240,
      tax_amount: 12,
      delivery_fee: 0,
      platform_fee: 5,
      discount_amount: 0,
      tip_amount: 0,
      total: 257,
      currency: 'INR',
    },
    pickup_details: {
      pickup_code: 'PKP-1234',
    },
    created_at: new Date(Date.now() - 1000 * 60 * 30).toISOString(),
    updated_at: new Date().toISOString(),
  },
  {
    id: '5',
    order_number: 'ORD-005',
    user_id: 'u5',
    vendor_id: 'v1',
    vendor_name: 'Fresh Mart',
    status: 'delivered',
    payment_status: 'completed',
    payment_method: 'wallet',
    delivery_type: 'delivery',
    items: [
      {
        id: 'i6',
        order_id: '5',
        product_id: 'p6',
        product_name: 'Artisan Cheese',
        quantity: 1,
        unit_price: 350,
        total_price: 350,
        tax_amount: 0,
        discount_amount: 0,
      },
    ],
    pricing: {
      subtotal: 350,
      tax_amount: 17.5,
      delivery_fee: 30,
      platform_fee: 5,
      discount_amount: 0,
      tip_amount: 20,
      total: 422.5,
      currency: 'INR',
    },
    delivery_address: {
      id: 'a5',
      user_id: 'u5',
      type: 'home',
      street_address: '321 Indiranagar',
      city: 'Bangalore',
      state: 'Karnataka',
      postal_code: '560038',
      country: 'India',
      contact_name: 'Alice Brown',
      contact_phone: '+91 98765 43213',
      is_default: true,
    },
    created_at: new Date(Date.now() - 1000 * 60 * 60 * 24).toISOString(),
    updated_at: new Date().toISOString(),
  },
];

const mockVendor = {
  name: "Fresh Mart",
  avatar: undefined,
  isOnline: true,
};

export default function VendorOrders() {
  const [isOnline, setIsOnline] = useState(mockVendor.isOnline);
  const [selectedOrder, setSelectedOrder] = useState<Order | null>(null);
  const [isOrderModalOpen, setIsOrderModalOpen] = useState(false);

  const handleViewOrderDetail = (order: Order) => {
    setSelectedOrder(order);
    setIsOrderModalOpen(true);
  };

  const handleAcceptOrder = (orderId: string) => {
    console.log('Accept order:', orderId);
    // Update order status logic here
  };

  const handleRejectOrder = (orderId: string, reason: string) => {
    console.log('Reject order:', orderId, reason);
    // Update order status logic here
  };

  const handleMarkReady = (orderId: string) => {
    console.log('Mark ready:', orderId);
    // Update order status logic here
  };

  const handleAssignDelivery = (orderId: string, partnerId: string) => {
    console.log('Assign delivery:', orderId, partnerId);
    // Assign delivery partner logic here
  };

  const handleUpdateStatus = (orderId: string, status: OrderStatus) => {
    console.log('Update status:', orderId, status);
    // Update order status logic here
  };

  const handlePrintInvoice = (orderId: string) => {
    console.log('Print invoice:', orderId);
    // Print invoice logic here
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
              <h1 className="text-2xl font-bold text-gray-900">Orders</h1>
              <p className="mt-1 text-gray-600">Manage and track all your customer orders</p>
            </div>
          </div>

          {/* Orders List */}
          <div className="mt-8">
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
      </main>

      {/* Order Detail Modal */}
      <OrderDetailModal
        order={selectedOrder}
        isOpen={isOrderModalOpen}
        onClose={() => setIsOrderModalOpen(false)}
        onPrintInvoice={handlePrintInvoice}
        onUpdateStatus={handleUpdateStatus}
      />
    </div>
  );
}
