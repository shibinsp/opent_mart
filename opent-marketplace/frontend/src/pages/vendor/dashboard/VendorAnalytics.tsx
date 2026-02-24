import { useState } from 'react';
import { VendorSidebar, SalesChart, DeliveryStaffList } from '@components/vendor';
import { StatsCards } from '@components/vendor';

// Mock data
const mockSalesData = [
  { date: '2024-01-01', revenue: 12000, orders: 45, customers: 38 },
  { date: '2024-01-02', revenue: 15000, orders: 52, customers: 45 },
  { date: '2024-01-03', revenue: 11000, orders: 38, customers: 32 },
  { date: '2024-01-04', revenue: 18000, orders: 65, customers: 55 },
  { date: '2024-01-05', revenue: 22000, orders: 78, customers: 68 },
  { date: '2024-01-06', revenue: 25000, orders: 85, customers: 72 },
  { date: '2024-01-07', revenue: 20000, orders: 70, customers: 60 },
  { date: '2024-01-08', revenue: 23000, orders: 82, customers: 70 },
  { date: '2024-01-09', revenue: 19000, orders: 68, customers: 58 },
  { date: '2024-01-10', revenue: 26000, orders: 90, customers: 78 },
  { date: '2024-01-11', revenue: 28000, orders: 95, customers: 82 },
  { date: '2024-01-12', revenue: 24000, orders: 80, customers: 70 },
  { date: '2024-01-13', revenue: 21000, orders: 72, customers: 65 },
  { date: '2024-01-14', revenue: 27000, orders: 92, customers: 80 },
  { date: '2024-01-15', revenue: 30000, orders: 105, customers: 90 },
];

const mockTopProducts = [
  { id: '1', name: 'Organic Bananas', total_sold: 120, revenue: 7200, image_url: undefined },
  { id: '2', name: 'Fresh Milk 1L', total_sold: 500, revenue: 40000, image_url: undefined },
  { id: '3', name: 'Sourdough Bread', total_sold: 89, revenue: 13350, image_url: undefined },
  { id: '4', name: 'Vegetable Box', total_sold: 45, revenue: 20250, image_url: undefined },
  { id: '5', name: 'Free Range Eggs', total_sold: 200, revenue: 8000, image_url: undefined },
  { id: '6', name: 'Artisan Cheese', total_sold: 35, revenue: 12250, image_url: undefined },
];

const mockDeliveryStaff = [
  {
    id: '1',
    name: 'Rahul Kumar',
    phone: '+91 98765 43210',
    email: 'rahul@example.com',
    status: 'active' as const,
    vehicle_type: 'bike' as const,
    vehicle_number: 'KA-01-AB-1234',
    rating: 4.8,
    total_deliveries: 156,
    is_available: true,
    documents_verified: true,
    joined_at: '2024-01-01T00:00:00Z',
  },
  {
    id: '2',
    name: 'Suresh Patel',
    phone: '+91 98765 43211',
    status: 'on_delivery' as const,
    vehicle_type: 'scooter' as const,
    vehicle_number: 'KA-01-CD-5678',
    rating: 4.5,
    total_deliveries: 89,
    is_available: true,
    documents_verified: true,
    joined_at: '2024-01-15T00:00:00Z',
  },
  {
    id: '3',
    name: 'Amit Singh',
    phone: '+91 98765 43212',
    status: 'off_duty' as const,
    vehicle_type: 'bike' as const,
    rating: 4.2,
    total_deliveries: 45,
    is_available: false,
    documents_verified: false,
    joined_at: '2024-02-01T00:00:00Z',
  },
];

const mockVendor = {
  name: "Fresh Mart",
  avatar: undefined,
  isOnline: true,
};

export default function VendorAnalytics() {
  const [isOnline, setIsOnline] = useState(mockVendor.isOnline);
  const [activeTab, setActiveTab] = useState<'overview' | 'staff'>('overview');

  const handleAddStaff = (staff: unknown) => {
    console.log('Add staff:', staff);
  };

  const handleEditStaff = (staff: unknown) => {
    console.log('Edit staff:', staff);
  };

  const handleDeleteStaff = (staffId: string) => {
    console.log('Delete staff:', staffId);
  };

  const handleToggleAvailability = (staffId: string, available: boolean) => {
    console.log('Toggle availability:', staffId, available);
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
              <h1 className="text-2xl font-bold text-gray-900">Analytics</h1>
              <p className="mt-1 text-gray-600">
                Track your business performance and manage operations
              </p>
            </div>
          </div>

          {/* Tabs */}
          <div className="mt-6 border-b border-gray-200">
            <div className="flex gap-1">
              <button
                onClick={() => setActiveTab('overview')}
                className={`border-b-2 px-4 py-3 text-sm font-medium transition-colors ${
                  activeTab === 'overview'
                    ? 'border-primary-500 text-primary-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                }`}
              >
                Sales Overview
              </button>
              <button
                onClick={() => setActiveTab('staff')}
                className={`border-b-2 px-4 py-3 text-sm font-medium transition-colors ${
                  activeTab === 'staff'
                    ? 'border-primary-500 text-primary-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700'
                }`}
              >
                Delivery Staff
              </button>
            </div>
          </div>

          {/* Content */}
          <div className="mt-6">
            {activeTab === 'overview' && (
              <div className="space-y-6">
                {/* Quick Stats */}
                <StatsCards
                  todayOrders={12}
                  todayRevenue={15420}
                  pendingOrders={5}
                  lowStockCount={3}
                  rating={4.8}
                  ordersTrend={{ value: 12, isPositive: true }}
                  revenueTrend={{ value: 8, isPositive: true }}
                />

                {/* Sales Chart */}
                <SalesChart
                  data={mockSalesData}
                  topProducts={mockTopProducts}
                />
              </div>
            )}

            {activeTab === 'staff' && (
              <DeliveryStaffList
                staff={mockDeliveryStaff}
                onAdd={handleAddStaff}
                onEdit={handleEditStaff}
                onDelete={handleDeleteStaff}
                onToggleAvailability={handleToggleAvailability}
              />
            )}
          </div>
        </div>
      </main>
    </div>
  );
}
