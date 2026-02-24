import { Suspense, lazy } from 'react';
import { Routes, Route } from 'react-router-dom';
import { ErrorBoundary } from '@components/common/ErrorBoundary';
import { MainLayout } from '@components/layout/MainLayout';
import { LoadingSpinner } from '@components/common/LoadingSpinner';
import { ProtectedRoute } from '@components/auth/ProtectedRoute';

// Lazy load pages for better performance
const HomePage = lazy(() => import('@pages/home/HomePage'));
const LoginPage = lazy(() => import('@pages/auth/LoginPage'));
const RegisterPage = lazy(() => import('@pages/auth/RegisterPage'));
const VendorListPage = lazy(() => import('@pages/vendor/VendorListPage'));
const VendorDetailPage = lazy(() => import('@pages/vendor/VendorDetailPage'));
const ProductListPage = lazy(() => import('@pages/product/ProductListPage'));
const ProductDetailPage = lazy(() => import('@pages/product/ProductDetailPage'));
const CartPage = lazy(() => import('@pages/cart/CartPage'));
const CheckoutPage = lazy(() => import('@pages/cart/CheckoutPage'));
const OrderHistoryPage = lazy(() => import('@pages/user/OrderHistoryPage'));
const OrderDetailPage = lazy(() => import('@pages/user/OrderDetailPage'));
const ProfilePage = lazy(() => import('@pages/user/ProfilePage'));
const AddressesPage = lazy(() => import('@pages/user/AddressesPage'));
const NotFoundPage = lazy(() => import('@pages/NotFoundPage'));

// Vendor dashboard pages
const VendorDashboard = lazy(() => import('@pages/vendor/dashboard/VendorDashboard'));
const VendorProducts = lazy(() => import('@pages/vendor/dashboard/VendorProducts'));
const VendorOrders = lazy(() => import('@pages/vendor/dashboard/VendorOrders'));
const VendorAnalytics = lazy(() => import('@pages/vendor/dashboard/VendorAnalytics'));

// Delivery app pages
const DeliveryLoginPage = lazy(() => import('@pages/delivery/DeliveryLoginPage'));
const DeliveryDashboard = lazy(() => import('@pages/delivery/DeliveryDashboard'));
const DeliveryCompletePage = lazy(() => import('@pages/delivery/DeliveryCompletePage'));

// Admin pages
const AdminDashboard = lazy(() => import('@pages/admin/AdminDashboard'));

function App() {
  return (
    <ErrorBoundary>
      <Suspense fallback={<LoadingSpinner fullScreen />}>
        <Routes>
          {/* Public Routes */}
          <Route path="/" element={<MainLayout />}>
            <Route index element={<HomePage />} />
            <Route path="login" element={<LoginPage />} />
            <Route path="register" element={<RegisterPage />} />
            <Route path="vendors" element={<VendorListPage />} />
            <Route path="vendors/:slug" element={<VendorDetailPage />} />
            <Route path="products" element={<ProductListPage />} />
            <Route path="products/:slug" element={<ProductDetailPage />} />
            <Route path="cart" element={<CartPage />} />
            
            {/* Protected Customer Routes */}
            <Route element={<ProtectedRoute allowedRoles={['customer']} />}>
              <Route path="checkout" element={<CheckoutPage />} />
              <Route path="orders" element={<OrderHistoryPage />} />
              <Route path="orders/:id" element={<OrderDetailPage />} />
              <Route path="profile" element={<ProfilePage />} />
              <Route path="addresses" element={<AddressesPage />} />
            </Route>

            {/* Protected Vendor Routes */}
            <Route element={<ProtectedRoute allowedRoles={['vendor']} />}>
              <Route path="vendor/dashboard" element={<VendorDashboard />} />
              <Route path="vendor/products" element={<VendorProducts />} />
              <Route path="vendor/orders" element={<VendorOrders />} />
              <Route path="vendor/analytics" element={<VendorAnalytics />} />
            </Route>

            {/* 404 */}
            <Route path="*" element={<NotFoundPage />} />
          </Route>

          {/* Delivery App Routes (Mobile-optimized, no MainLayout) */}
          <Route path="/delivery/login" element={<DeliveryLoginPage />} />
          <Route element={<ProtectedRoute allowedRoles={['delivery']} />}>
            <Route path="/delivery" element={<DeliveryDashboard />} />
            <Route path="/delivery/orders/:id/complete" element={<DeliveryCompletePage />} />
          </Route>

          {/* Admin Routes (No MainLayout) */}
          <Route element={<ProtectedRoute allowedRoles={['admin']} />}>
            <Route path="/admin/*" element={<AdminDashboard />} />
          </Route>
        </Routes>
      </Suspense>
    </ErrorBoundary>
  );
}

export default App;
