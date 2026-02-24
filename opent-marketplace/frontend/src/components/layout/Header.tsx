import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Search, ShoppingCart, User, Menu, X, MapPin, Store } from 'lucide-react';
import { Button } from '@components/common/Button';
import { useAuth } from '@hooks/useAuth';
import { useCart } from '@hooks/useCart';
import { useUIStore } from '@store/uiStore';
import { cn } from '@utils/cn';

export function Header() {
  const navigate = useNavigate();
  const { user, isAuthenticated, logout } = useAuth();
  const { itemCount } = useCart();
  const { isMobileMenuOpen, setMobileMenuOpen } = useUIStore();
  const [searchQuery, setSearchQuery] = useState('');

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    if (searchQuery.trim()) {
      navigate(`/products?q=${encodeURIComponent(searchQuery)}`);
    }
  };

  return (
    <header className="sticky top-0 z-40 w-full bg-white shadow-sm">
      {/* Top bar */}
      <div className="bg-primary-600 text-white">
        <div className="mx-auto flex h-8 max-w-7xl items-center justify-center px-4 text-sm">
          <span>Free delivery on your first order! Use code: WELCOME</span>
        </div>
      </div>

      {/* Main header */}
      <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
        <div className="flex h-16 items-center justify-between gap-4">
          {/* Logo */}
          <Link to="/" className="flex items-center gap-2">
            <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-primary-600 text-white">
              <Store className="h-6 w-6" />
            </div>
            <span className="text-xl font-bold text-gray-900">Opent</span>
          </Link>

          {/* Search - Desktop */}
          <form
            onSubmit={handleSearch}
            className="hidden flex-1 max-w-xl md:block"
          >
            <div className="relative">
              <input
                type="text"
                placeholder="Search for products, vendors..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full rounded-full border border-gray-300 bg-gray-50 py-2 pl-4 pr-12 text-sm focus:border-primary-500 focus:bg-white focus:outline-none focus:ring-2 focus:ring-primary-500/20"
              />
              <button
                type="submit"
                className="absolute right-1 top-1/2 -translate-y-1/2 rounded-full bg-primary-600 p-1.5 text-white hover:bg-primary-700"
              >
                <Search className="h-4 w-4" />
              </button>
            </div>
          </form>

          {/* Actions */}
          <div className="flex items-center gap-2">
            {/* Location */}
            <button className="hidden items-center gap-1.5 rounded-lg px-3 py-2 text-sm font-medium text-gray-700 hover:bg-gray-100 sm:flex">
              <MapPin className="h-4 w-4" />
              <span className="max-w-[100px] truncate">Select Location</span>
            </button>

            {/* Cart */}
            <Link
              to="/cart"
              className="relative rounded-lg p-2 text-gray-700 hover:bg-gray-100"
            >
              <ShoppingCart className="h-5 w-5" />
              {itemCount > 0 && (
                <span className="absolute -right-1 -top-1 flex h-5 w-5 items-center justify-center rounded-full bg-primary-600 text-xs font-medium text-white">
                  {itemCount > 99 ? '99+' : itemCount}
                </span>
              )}
            </Link>

            {/* User */}
            {isAuthenticated ? (
              <div className="relative group">
                <button className="flex items-center gap-2 rounded-lg p-2 text-gray-700 hover:bg-gray-100">
                  <div className="flex h-8 w-8 items-center justify-center rounded-full bg-primary-100 text-primary-700">
                    {user?.avatar_url ? (
                      <img
                        src={user.avatar_url}
                        alt={user.full_name}
                        className="h-full w-full rounded-full object-cover"
                      />
                    ) : (
                      <User className="h-4 w-4" />
                    )}
                  </div>
                  <span className="hidden text-sm font-medium lg:block">
                    {user?.full_name?.split(' ')[0]}
                  </span>
                </button>

                {/* Dropdown */}
                <div className="absolute right-0 top-full mt-1 hidden w-48 rounded-lg border border-gray-200 bg-white py-1 shadow-lg group-hover:block">
                  <Link
                    to="/profile"
                    className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                  >
                    My Profile
                  </Link>
                  <Link
                    to="/orders"
                    className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                  >
                    My Orders
                  </Link>
                  <Link
                    to="/addresses"
                    className="block px-4 py-2 text-sm text-gray-700 hover:bg-gray-100"
                  >
                    Addresses
                  </Link>
                  <hr className="my-1" />
                  <button
                    onClick={() => logout()}
                    className="block w-full px-4 py-2 text-left text-sm text-danger-600 hover:bg-gray-100"
                  >
                    Logout
                  </button>
                </div>
              </div>
            ) : (
              <Button
                variant="outline"
                size="sm"
                onClick={() => navigate('/login')}
              >
                Sign In
              </Button>
            )}

            {/* Mobile menu button */}
            <button
              className="rounded-lg p-2 text-gray-700 hover:bg-gray-100 md:hidden"
              onClick={() => setMobileMenuOpen(!isMobileMenuOpen)}
            >
              {isMobileMenuOpen ? (
                <X className="h-5 w-5" />
              ) : (
                <Menu className="h-5 w-5" />
              )}
            </button>
          </div>
        </div>

        {/* Navigation - Desktop */}
        <nav className="hidden border-t border-gray-100 py-3 md:block">
          <div className="flex items-center gap-6">
            <Link
              to="/vendors"
              className="text-sm font-medium text-gray-700 hover:text-primary-600"
            >
              All Vendors
            </Link>
            <Link
              to="/products"
              className="text-sm font-medium text-gray-700 hover:text-primary-600"
            >
              Products
            </Link>
            <Link
              to="/products?category=fresh-produce"
              className="text-sm font-medium text-gray-700 hover:text-primary-600"
            >
              Fresh Produce
            </Link>
            <Link
              to="/products?category=bakery"
              className="text-sm font-medium text-gray-700 hover:text-primary-600"
            >
              Bakery
            </Link>
            <Link
              to="/products?category=local-specialties"
              className="text-sm font-medium text-gray-700 hover:text-primary-600"
            >
              Local Specialties
            </Link>
          </div>
        </nav>
      </div>

      {/* Mobile menu */}
      <div
        className={cn(
          'border-t border-gray-100 bg-white md:hidden',
          isMobileMenuOpen ? 'block' : 'hidden'
        )}
      >
        <div className="space-y-1 px-4 py-3">
          {/* Mobile Search */}
          <form onSubmit={handleSearch} className="mb-4">
            <div className="relative">
              <input
                type="text"
                placeholder="Search..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                className="w-full rounded-lg border border-gray-300 bg-gray-50 py-2 pl-4 pr-10 text-sm focus:border-primary-500 focus:bg-white focus:outline-none"
              />
              <Search className="absolute right-3 top-1/2 h-4 w-4 -translate-y-1/2 text-gray-400" />
            </div>
          </form>

          <Link
            to="/vendors"
            className="block rounded-lg px-3 py-2 text-base font-medium text-gray-700 hover:bg-gray-100"
          >
            All Vendors
          </Link>
          <Link
            to="/products"
            className="block rounded-lg px-3 py-2 text-base font-medium text-gray-700 hover:bg-gray-100"
          >
            Products
          </Link>
          <Link
            to="/orders"
            className="block rounded-lg px-3 py-2 text-base font-medium text-gray-700 hover:bg-gray-100"
          >
            My Orders
          </Link>
          <Link
            to="/profile"
            className="block rounded-lg px-3 py-2 text-base font-medium text-gray-700 hover:bg-gray-100"
          >
            My Profile
          </Link>
        </div>
      </div>
    </header>
  );
}
