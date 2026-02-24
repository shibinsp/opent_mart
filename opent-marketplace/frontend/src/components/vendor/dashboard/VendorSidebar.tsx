import { useState } from 'react';
import { NavLink, useLocation } from 'react-router-dom';
import { cn } from '@utils/cn';
import {
  LayoutDashboard,
  ShoppingBag,
  Package,
  BarChart3,
  Settings,
  Menu,
  X,
  ChevronRight,
  Store,
  Power,
} from 'lucide-react';
import { Button } from '@components/common/Button';

interface VendorSidebarProps {
  vendorName: string;
  vendorAvatar?: string;
  isOnline: boolean;
  onToggleOnline: (online: boolean) => void;
}

const navigation = [
  { name: 'Dashboard', href: '/vendor/dashboard', icon: LayoutDashboard },
  { name: 'Orders', href: '/vendor/orders', icon: ShoppingBag },
  { name: 'Products', href: '/vendor/products', icon: Package },
  { name: 'Analytics', href: '/vendor/analytics', icon: BarChart3 },
  { name: 'Settings', href: '/vendor/settings', icon: Settings },
];

export function VendorSidebar({
  vendorName,
  vendorAvatar,
  isOnline,
  onToggleOnline,
}: VendorSidebarProps) {
  const [isMobileMenuOpen, setIsMobileMenuOpen] = useState(false);
  const location = useLocation();

  const toggleMobileMenu = () => setIsMobileMenuOpen(!isMobileMenuOpen);

  return (
    <>
      {/* Mobile Menu Button */}
      <div className="fixed left-4 top-4 z-50 lg:hidden">
        <Button
          variant="outline"
          size="sm"
          onClick={toggleMobileMenu}
          className="h-10 w-10 p-0"
        >
          {isMobileMenuOpen ? (
            <X className="h-5 w-5" />
          ) : (
            <Menu className="h-5 w-5" />
          )}
        </Button>
      </div>

      {/* Mobile Overlay */}
      {isMobileMenuOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/50 lg:hidden"
          onClick={() => setIsMobileMenuOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={cn(
          'fixed left-0 top-0 z-40 h-screen w-72 transform bg-white shadow-xl transition-transform duration-300 ease-in-out lg:translate-x-0',
          isMobileMenuOpen ? 'translate-x-0' : '-translate-x-full'
        )}
      >
        {/* Vendor Profile Summary */}
        <div className="border-b border-gray-100 p-6">
          <div className="flex items-center gap-4">
            <div className="relative">
              {vendorAvatar ? (
                <img
                  src={vendorAvatar}
                  alt={vendorName}
                  className="h-14 w-14 rounded-full object-cover ring-2 ring-gray-100"
                />
              ) : (
                <div className="flex h-14 w-14 items-center justify-center rounded-full bg-primary-100 ring-2 ring-gray-100">
                  <Store className="h-7 w-7 text-primary-600" />
                </div>
              )}
              <span
                className={cn(
                  'absolute -bottom-0.5 -right-0.5 h-4 w-4 rounded-full border-2 border-white',
                  isOnline ? 'bg-green-500' : 'bg-gray-400'
                )}
              />
            </div>
            <div className="flex-1 min-w-0">
              <h3 className="truncate font-semibold text-gray-900">{vendorName}</h3>
              <p className="text-sm text-gray-500">
                {isOnline ? 'Online' : 'Offline'}
              </p>
            </div>
          </div>

          {/* Online Toggle */}
          <button
            onClick={() => onToggleOnline(!isOnline)}
            className={cn(
              'mt-4 flex w-full items-center justify-between rounded-lg border px-4 py-2.5 transition-colors',
              isOnline
                ? 'border-green-200 bg-green-50 text-green-700'
                : 'border-gray-200 bg-gray-50 text-gray-600'
            )}
          >
            <div className="flex items-center gap-2">
              <Power className="h-4 w-4" />
              <span className="text-sm font-medium">
                {isOnline ? 'Accepting Orders' : 'Not Accepting'}
              </span>
            </div>
            <div
              className={cn(
                'relative h-5 w-9 rounded-full transition-colors',
                isOnline ? 'bg-green-500' : 'bg-gray-300'
              )}
            >
              <span
                className={cn(
                  'absolute top-0.5 h-4 w-4 rounded-full bg-white shadow-sm transition-transform',
                  isOnline ? 'left-4.5 translate-x-0' : 'left-0.5'
                )}
              />
            </div>
          </button>
        </div>

        {/* Navigation Links */}
        <nav className="flex-1 space-y-1 p-4">
          {navigation.map((item) => {
            const isActive = location.pathname === item.href;
            const Icon = item.icon;

            return (
              <NavLink
                key={item.name}
                to={item.href}
                onClick={() => setIsMobileMenuOpen(false)}
                className={cn(
                  'group flex items-center justify-between rounded-lg px-4 py-3 text-sm font-medium transition-colors',
                  isActive
                    ? 'bg-primary-50 text-primary-700'
                    : 'text-gray-700 hover:bg-gray-50 hover:text-gray-900'
                )}
              >
                <div className="flex items-center gap-3">
                  <Icon
                    className={cn(
                      'h-5 w-5 transition-colors',
                      isActive ? 'text-primary-600' : 'text-gray-400 group-hover:text-gray-600'
                    )}
                  />
                  <span>{item.name}</span>
                </div>
                {isActive && (
                  <ChevronRight className="h-4 w-4 text-primary-600" />
                )}
              </NavLink>
            );
          })}
        </nav>

        {/* Footer Info */}
        <div className="border-t border-gray-100 p-4">
          <div className="rounded-lg bg-gray-50 p-4">
            <p className="text-xs text-gray-500">Need help?</p>
            <a
              href="mailto:support@opent.com"
              className="mt-1 text-sm font-medium text-primary-600 hover:text-primary-700"
            >
              Contact Support
            </a>
          </div>
        </div>
      </aside>
    </>
  );
}

export default VendorSidebar;
