import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../../components/common/Button';
import { Badge } from '../../components/common/Badge';
import { useAuthStore } from '../../store/authStore';
import { 
  Power, 
  MapPin, 
  Package, 
  Clock, 
  CheckCircle, 
  Navigation,
  Phone,
  User,
  TrendingUp,
  Star
} from 'lucide-react';

interface DeliveryOrder {
  id: string;
  orderNumber: string;
  customerName: string;
  customerPhone: string;
  address: string;
  items: { name: string; quantity: number }[];
  status: 'assigned' | 'picked_up' | 'in_transit' | 'arrived' | 'delivered';
  vendorName: string;
  vendorAddress: string;
  total: number;
  deliveryFee: number;
}

export const DeliveryDashboard: React.FC = () => {
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();
  const [isOnline, setIsOnline] = useState(false);
  const [activeOrders, setActiveOrders] = useState<DeliveryOrder[]>([]);
  const [stats, setStats] = useState({
    todayDeliveries: 12,
    todayEarnings: 480,
    rating: 4.8,
    totalDeliveries: 156
  });

  // Mock data for demonstration
  useEffect(() => {
    setActiveOrders([
      {
        id: '1',
        orderNumber: 'ORD-240224-001',
        customerName: 'Rahul Sharma',
        customerPhone: '+91 98765 43210',
        address: '123 Main Street, Koramangala, Bangalore',
        items: [
          { name: 'Fresh Milk 1L', quantity: 2 },
          { name: 'Brown Bread', quantity: 1 }
        ],
        status: 'assigned',
        vendorName: 'Fresh Dairy Store',
        vendorAddress: '45 Dairy Road, Koramangala',
        total: 245,
        deliveryFee: 30
      }
    ]);
  }, []);

  const toggleOnlineStatus = () => {
    setIsOnline(!isOnline);
  };

  const handleAcceptOrder = (orderId: string) => {
    setActiveOrders(orders => 
      orders.map(o => o.id === orderId ? { ...o, status: 'picked_up' as const } : o)
    );
  };

  const handleStatusUpdate = (orderId: string, newStatus: DeliveryOrder['status']) => {
    setActiveOrders(orders => 
      orders.map(o => o.id === orderId ? { ...o, status: newStatus } : o)
    );
  };

  const getStatusBadge = (status: DeliveryOrder['status']) => {
    const configs = {
      assigned: { variant: 'warning' as const, label: 'New Assignment' },
      picked_up: { variant: 'info' as const, label: 'Picked Up' },
      in_transit: { variant: 'primary' as const, label: 'On the Way' },
      arrived: { variant: 'secondary' as const, label: 'Arrived' },
      delivered: { variant: 'success' as const, label: 'Delivered' }
    };
    const config = configs[status];
    return <Badge variant={config.variant}>{config.label}</Badge>;
  };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow-sm sticky top-0 z-10">
        <div className="max-w-lg mx-auto px-4 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 bg-gradient-to-br from-green-500 to-emerald-600 rounded-full flex items-center justify-center">
              <User className="w-5 h-5 text-white" />
            </div>
            <div>
              <h1 className="font-semibold text-gray-900">{user?.full_name || 'Delivery Partner'}</h1>
              <div className="flex items-center gap-1 text-sm text-gray-500">
                <Star className="w-3 h-3 fill-yellow-400 text-yellow-400" />
                <span>{stats.rating}</span>
              </div>
            </div>
          </div>
          
          <Button
            variant={isOnline ? 'default' : 'outline'}
            size="sm"
            onClick={toggleOnlineStatus}
            className={isOnline ? 'bg-green-500 hover:bg-green-600' : ''}
          >
            <Power className="w-4 h-4 mr-1" />
            {isOnline ? 'Online' : 'Offline'}
          </Button>
        </div>
      </header>

      <main className="max-w-lg mx-auto px-4 py-4 pb-24">
        {/* Stats Cards */}
        <div className="grid grid-cols-2 gap-3 mb-4">
          <div className="bg-white rounded-xl p-4 shadow-sm">
            <div className="flex items-center gap-2 text-gray-500 mb-1">
              <Package className="w-4 h-4" />
              <span className="text-xs">Today's Deliveries</span>
            </div>
            <p className="text-2xl font-bold text-gray-900">{stats.todayDeliveries}</p>
          </div>
          
          <div className="bg-white rounded-xl p-4 shadow-sm">
            <div className="flex items-center gap-2 text-gray-500 mb-1">
              <TrendingUp className="w-4 h-4" />
              <span className="text-xs">Today's Earnings</span>
            </div>
            <p className="text-2xl font-bold text-green-600">₹{stats.todayEarnings}</p>
          </div>
        </div>

        {/* Active Orders */}
        <div className="mb-4">
          <h2 className="text-lg font-semibold text-gray-900 mb-3">Active Orders</h2>
          
          {activeOrders.length === 0 ? (
            <div className="bg-white rounded-xl p-8 text-center shadow-sm">
              <div className="w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mx-auto mb-3">
                <Package className="w-8 h-8 text-gray-400" />
              </div>
              <p className="text-gray-500">No active orders</p>
              <p className="text-sm text-gray-400 mt-1">Go online to receive assignments</p>
            </div>
          ) : (
            <div className="space-y-3">
              {activeOrders.map(order => (
                <div key={order.id} className="bg-white rounded-xl shadow-sm overflow-hidden">
                  {/* Order Header */}
                  <div className="p-4 border-b border-gray-100">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-gray-600">{order.orderNumber}</span>
                      {getStatusBadge(order.status)}
                    </div>
                    <p className="font-semibold text-gray-900">{order.vendorName}</p>
                    <p className="text-sm text-gray-500">{order.vendorAddress}</p>
                  </div>

                  {/* Order Items */}
                  <div className="p-4 border-b border-gray-100 bg-gray-50">
                    <p className="text-xs font-medium text-gray-500 mb-2">ITEMS</p>
                    {order.items.map((item, idx) => (
                      <div key={idx} className="flex justify-between text-sm">
                        <span className="text-gray-700">{item.name}</span>
                        <span className="text-gray-500">x{item.quantity}</span>
                      </div>
                    ))}
                  </div>

                  {/* Delivery Details */}
                  <div className="p-4 border-b border-gray-100">
                    <p className="text-xs font-medium text-gray-500 mb-2">DELIVER TO</p>
                    <p className="font-medium text-gray-900">{order.customerName}</p>
                    <p className="text-sm text-gray-500">{order.address}</p>
                    <div className="flex items-center gap-2 mt-2">
                      <Phone className="w-4 h-4 text-gray-400" />
                      <a href={`tel:${order.customerPhone}`} className="text-sm text-blue-600">
                        {order.customerPhone}
                      </a>
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="p-4">
                    {order.status === 'assigned' && (
                      <div className="flex gap-2">
                        <Button 
                          className="flex-1 bg-green-500 hover:bg-green-600"
                          onClick={() => handleAcceptOrder(order.id)}
                        >
                          <CheckCircle className="w-4 h-4 mr-1" />
                          Accept
                        </Button>
                        <Button variant="outline" className="flex-1">
                          <Navigation className="w-4 h-4 mr-1" />
                          Navigate
                        </Button>
                      </div>
                    )}
                    
                    {order.status === 'picked_up' && (
                      <Button 
                        className="w-full"
                        onClick={() => handleStatusUpdate(order.id, 'in_transit')}
                      >
                        <Navigation className="w-4 h-4 mr-1" />
                        Start Delivery
                      </Button>
                    )}
                    
                    {order.status === 'in_transit' && (
                      <Button 
                        className="w-full"
                        onClick={() => handleStatusUpdate(order.id, 'arrived')}
                      >
                        <MapPin className="w-4 h-4 mr-1" />
                        Mark Arrived
                      </Button>
                    )}
                    
                    {order.status === 'arrived' && (
                      <Button 
                        className="w-full bg-green-500 hover:bg-green-600"
                        onClick={() => navigate(`/delivery/orders/${order.id}/complete`)}
                      >
                        <CheckCircle className="w-4 h-4 mr-1" />
                        Complete Delivery
                      </Button>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Quick Actions */}
        <div className="grid grid-cols-2 gap-3">
          <button className="bg-white rounded-xl p-4 shadow-sm text-left">
            <Clock className="w-6 h-6 text-blue-500 mb-2" />
            <p className="font-medium text-gray-900">History</p>
            <p className="text-sm text-gray-500">Past deliveries</p>
          </button>
          
          <button className="bg-white rounded-xl p-4 shadow-sm text-left">
            <TrendingUp className="w-6 h-6 text-purple-500 mb-2" />
            <p className="font-medium text-gray-900">Earnings</p>
            <p className="text-sm text-gray-500">View all earnings</p>
          </button>
        </div>
      </main>

      {/* Bottom Navigation */}
      <nav className="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200">
        <div className="max-w-lg mx-auto px-4 py-2 flex justify-around">
          <button className="flex flex-col items-center p-2 text-green-600">
            <Package className="w-6 h-6" />
            <span className="text-xs mt-1">Orders</span>
          </button>
          <button className="flex flex-col items-center p-2 text-gray-400">
            <Clock className="w-6 h-6" />
            <span className="text-xs mt-1">History</span>
          </button>
          <button className="flex flex-col items-center p-2 text-gray-400">
            <User className="w-6 h-6" />
            <span className="text-xs mt-1">Profile</span>
          </button>
        </div>
      </nav>
    </div>
  );
};
