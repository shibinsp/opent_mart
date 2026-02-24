import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../../components/common/Button';
import { Badge } from '../../components/common/Badge';
import { 
  LayoutDashboard, 
  Users, 
  Store, 
  ShoppingBag, 
  Settings,
  LogOut,
  TrendingUp,
  TrendingDown,
  DollarSign,
  Package,
  UserCheck,
  Clock,
  CheckCircle,
  XCircle
} from 'lucide-react';

interface NavItem {
  id: string;
  label: string;
  icon: React.ReactNode;
}

const navItems: NavItem[] = [
  { id: 'dashboard', label: 'Dashboard', icon: <LayoutDashboard className="w-5 h-5" /> },
  { id: 'vendors', label: 'Vendors', icon: <Store className="w-5 h-5" /> },
  { id: 'users', label: 'Users', icon: <Users className="w-5 h-5" /> },
  { id: 'orders', label: 'Orders', icon: <ShoppingBag className="w-5 h-5" /> },
  { id: 'settings', label: 'Settings', icon: <Settings className="w-5 h-5" /> },
];

export const AdminDashboard: React.FC = () => {
  const navigate = useNavigate();
  const [activeTab, setActiveTab] = useState('dashboard');
  const [isSidebarOpen, setIsSidebarOpen] = useState(true);

  // Mock stats data
  const stats = {
    totalRevenue: 1250000,
    revenueChange: 12.5,
    totalOrders: 3456,
    ordersChange: 8.3,
    totalUsers: 8920,
    usersChange: 15.2,
    totalVendors: 156,
    vendorsChange: 5.7,
    pendingVendors: 12,
    pendingOrders: 45
  };

  // Mock recent orders
  const recentOrders = [
    { id: 'ORD-240224-001', customer: 'Rahul Sharma', vendor: 'Fresh Dairy', amount: 245, status: 'pending' },
    { id: 'ORD-240224-002', customer: 'Priya Patel', vendor: 'Green Grocers', amount: 520, status: 'accepted' },
    { id: 'ORD-240224-003', customer: 'Amit Kumar', vendor: 'Bakery Delight', amount: 180, status: 'delivered' },
    { id: 'ORD-240224-004', customer: 'Sneha Gupta', vendor: 'Fresh Dairy', amount: 350, status: 'preparing' },
  ];

  // Mock pending vendors
  const pendingVendors = [
    { id: 1, name: 'Fresh Dairy Store', owner: 'Rajesh Kumar', type: 'Dairy', submittedAt: '2 hours ago' },
    { id: 2, name: 'Green Grocers', owner: 'Priya Sharma', type: 'Grocery', submittedAt: '5 hours ago' },
    { id: 3, name: 'Bakery Delight', owner: 'Amit Patel', type: 'Bakery', submittedAt: '1 day ago' },
  ];

  const getStatusBadge = (status: string) => {
    const configs: Record<string, { variant: 'default' | 'secondary' | 'success' | 'warning' | 'danger'; label: string }> = {
      pending: { variant: 'warning', label: 'Pending' },
      accepted: { variant: 'secondary', label: 'Accepted' },
      preparing: { variant: 'default', label: 'Preparing' },
      delivered: { variant: 'success', label: 'Delivered' },
      cancelled: { variant: 'danger', label: 'Cancelled' },
    };
    const config = configs[status];
    return <Badge variant={config.variant}>{config.label}</Badge>;
  };

  const renderContent = () => {
    switch (activeTab) {
      case 'dashboard':
        return (
          <div className="space-y-6">
            {/* Stats Grid */}
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              <StatCard
                title="Total Revenue"
                value={`₹${(stats.totalRevenue / 100000).toFixed(1)}L`}
                change={stats.revenueChange}
                icon={<DollarSign className="w-6 h-6 text-green-600" />}
                trend="up"
              />
              <StatCard
                title="Total Orders"
                value={stats.totalOrders.toLocaleString()}
                change={stats.ordersChange}
                icon={<ShoppingBag className="w-6 h-6 text-blue-600" />}
                trend="up"
              />
              <StatCard
                title="Total Users"
                value={stats.totalUsers.toLocaleString()}
                change={stats.usersChange}
                icon={<Users className="w-6 h-6 text-purple-600" />}
                trend="up"
              />
              <StatCard
                title="Total Vendors"
                value={stats.totalVendors.toString()}
                change={stats.vendorsChange}
                icon={<Store className="w-6 h-6 text-orange-600" />}
                trend="up"
              />
            </div>

            {/* Pending Actions */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* Pending Vendors */}
              <div className="bg-white rounded-xl shadow-sm p-6">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold text-gray-900">Pending Vendor Approvals</h3>
                  <Badge variant="warning">{stats.pendingVendors} pending</Badge>
                </div>
                <div className="space-y-3">
                  {pendingVendors.map(vendor => (
                    <div key={vendor.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                      <div>
                        <p className="font-medium text-gray-900">{vendor.name}</p>
                        <p className="text-sm text-gray-500">{vendor.owner} • {vendor.type}</p>
                        <p className="text-xs text-gray-400">Submitted {vendor.submittedAt}</p>
                      </div>
                      <div className="flex gap-2">
                        <Button size="sm" variant="outline" className="text-red-600 hover:bg-red-50">
                          Reject
                        </Button>
                        <Button size="sm" className="bg-green-500 hover:bg-green-600">
                          Approve
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
                <Button variant="outline" className="w-full mt-4">
                  View All Pending
                </Button>
              </div>

              {/* Recent Orders */}
              <div className="bg-white rounded-xl shadow-sm p-6">
                <div className="flex items-center justify-between mb-4">
                  <h3 className="text-lg font-semibold text-gray-900">Recent Orders</h3>
                  <Badge variant="default">{stats.pendingOrders} pending</Badge>
                </div>
                <div className="space-y-3">
                  {recentOrders.map(order => (
                    <div key={order.id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                      <div>
                        <p className="font-medium text-gray-900">{order.id}</p>
                        <p className="text-sm text-gray-500">{order.customer} • {order.vendor}</p>
                      </div>
                      <div className="text-right">
                        <p className="font-medium text-gray-900">₹{order.amount}</p>
                        {getStatusBadge(order.status)}
                      </div>
                    </div>
                  ))}
                </div>
                <Button variant="outline" className="w-full mt-4">
                  View All Orders
                </Button>
              </div>
            </div>
          </div>
        );
      default:
        return (
          <div className="bg-white rounded-xl shadow-sm p-6">
            <h2 className="text-xl font-semibold text-gray-900 mb-4">
              {navItems.find(i => i.id === activeTab)?.label}
            </h2>
            <p className="text-gray-500">This section is coming soon...</p>
          </div>
        );
    }
  };

  return (
    <div className="min-h-screen bg-gray-50 flex">
      {/* Sidebar */}
      <aside className={`${isSidebarOpen ? 'w-64' : 'w-20'} bg-white shadow-lg transition-all duration-300 flex flex-col`}>
        {/* Logo */}
        <div className="p-6 border-b border-gray-200">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-xl flex items-center justify-center">
              <LayoutDashboard className="w-6 h-6 text-white" />
            </div>
            {isSidebarOpen && (
              <div>
                <h1 className="font-bold text-gray-900">Opent</h1>
                <p className="text-xs text-gray-500">Admin Panel</p>
              </div>
            )}
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex-1 p-4">
          <ul className="space-y-2">
            {navItems.map(item => (
              <li key={item.id}>
                <button
                  onClick={() => setActiveTab(item.id)}
                  className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
                    activeTab === item.id
                      ? 'bg-blue-50 text-blue-600'
                      : 'text-gray-600 hover:bg-gray-50'
                  }`}
                >
                  {item.icon}
                  {isSidebarOpen && <span className="font-medium">{item.label}</span>}
                </button>
              </li>
            ))}
          </ul>
        </nav>

        {/* Logout */}
        <div className="p-4 border-t border-gray-200">
          <button className="w-full flex items-center gap-3 px-4 py-3 text-gray-600 hover:bg-gray-50 rounded-lg transition-colors">
            <LogOut className="w-5 h-5" />
            {isSidebarOpen && <span className="font-medium">Logout</span>}
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <main className="flex-1 overflow-auto">
        {/* Header */}
        <header className="bg-white shadow-sm sticky top-0 z-10">
          <div className="px-6 py-4 flex items-center justify-between">
            <button
              onClick={() => setIsSidebarOpen(!isSidebarOpen)}
              className="p-2 hover:bg-gray-100 rounded-lg"
            >
              <LayoutDashboard className="w-5 h-5 text-gray-600" />
            </button>
            <div className="flex items-center gap-4">
              <div className="flex items-center gap-2">
                <div className="w-8 h-8 bg-gradient-to-br from-blue-500 to-indigo-600 rounded-full flex items-center justify-center">
                  <UserCheck className="w-4 h-4 text-white" />
                </div>
                <span className="font-medium text-gray-700">Admin User</span>
              </div>
            </div>
          </div>
        </header>

        {/* Content */}
        <div className="p-6">
          {renderContent()}
        </div>
      </main>
    </div>
  );
};

interface StatCardProps {
  title: string;
  value: string;
  change: number;
  icon: React.ReactNode;
  trend: 'up' | 'down';
}

const StatCard: React.FC<StatCardProps> = ({ title, value, change, icon, trend }) => (
  <div className="bg-white rounded-xl shadow-sm p-6">
    <div className="flex items-start justify-between">
      <div>
        <p className="text-sm text-gray-500 mb-1">{title}</p>
        <p className="text-2xl font-bold text-gray-900">{value}</p>
        <div className={`flex items-center gap-1 mt-2 text-sm ${trend === 'up' ? 'text-green-600' : 'text-red-600'}`}>
          {trend === 'up' ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
          <span>{change > 0 ? '+' : ''}{change}%</span>
          <span className="text-gray-400">vs last month</span>
        </div>
      </div>
      <div className="p-3 bg-gray-50 rounded-lg">
        {icon}
      </div>
    </div>
  </div>
);
