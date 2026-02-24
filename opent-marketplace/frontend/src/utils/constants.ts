// App Configuration
export const APP_NAME = import.meta.env.VITE_APP_NAME || 'Opent';
export const APP_VERSION = import.meta.env.VITE_APP_VERSION || '1.0.0';
export const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1';
export const DEFAULT_CURRENCY = import.meta.env.VITE_CURRENCY || 'USD';
export const DEFAULT_LANGUAGE = import.meta.env.VITE_DEFAULT_LANGUAGE || 'en';

// Pagination
export const DEFAULT_PAGE_SIZE = 20;
export const MAX_PAGE_SIZE = 100;

// File Upload
export const MAX_UPLOAD_SIZE = parseInt(import.meta.env.VITE_MAX_UPLOAD_SIZE || '5242880', 10);
export const ALLOWED_IMAGE_TYPES = ['image/jpeg', 'image/png', 'image/webp', 'image/gif'];
export const ALLOWED_DOCUMENT_TYPES = ['application/pdf', 'application/msword', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'];

// Order Status Colors
export const ORDER_STATUS_COLORS = {
  pending: 'bg-yellow-100 text-yellow-800',
  confirmed: 'bg-blue-100 text-blue-800',
  preparing: 'bg-purple-100 text-purple-800',
  ready_for_pickup: 'bg-indigo-100 text-indigo-800',
  out_for_delivery: 'bg-orange-100 text-orange-800',
  delivered: 'bg-green-100 text-green-800',
  cancelled: 'bg-red-100 text-red-800',
  refunded: 'bg-gray-100 text-gray-800',
} as const;

// Payment Status Colors
export const PAYMENT_STATUS_COLORS = {
  pending: 'bg-yellow-100 text-yellow-800',
  processing: 'bg-blue-100 text-blue-800',
  completed: 'bg-green-100 text-green-800',
  failed: 'bg-red-100 text-red-800',
  refunded: 'bg-gray-100 text-gray-800',
  partially_refunded: 'bg-orange-100 text-orange-800',
} as const;

// User Roles
export const USER_ROLES = {
  CUSTOMER: 'customer',
  VENDOR: 'vendor',
  ADMIN: 'admin',
  DELIVERY_PARTNER: 'delivery_partner',
} as const;

// Local Storage Keys
export const STORAGE_KEYS = {
  ACCESS_TOKEN: 'opent_access_token',
  REFRESH_TOKEN: 'opent_refresh_token',
  USER: 'opent_user',
  CART: 'opent_cart',
  THEME: 'opent_theme',
  LANGUAGE: 'opent_language',
  RECENT_SEARCHES: 'opent_recent_searches',
  WISHLIST: 'opent_wishlist',
} as const;

// Query Keys for React Query
export const QUERY_KEYS = {
  AUTH: {
    USER: 'auth-user',
    SESSION: 'auth-session',
  },
  VENDORS: {
    ALL: 'vendors',
    DETAIL: 'vendor-detail',
    PRODUCTS: 'vendor-products',
  },
  PRODUCTS: {
    ALL: 'products',
    DETAIL: 'product-detail',
    CATEGORIES: 'product-categories',
    SEARCH: 'product-search',
  },
  CART: {
    DETAIL: 'cart',
  },
  ORDERS: {
    ALL: 'orders',
    DETAIL: 'order-detail',
    TRACKING: 'order-tracking',
  },
  USER: {
    PROFILE: 'user-profile',
    ADDRESSES: 'user-addresses',
    ORDERS: 'user-orders',
  },
} as const;

// Business Hours Default
export const DEFAULT_BUSINESS_HOURS = {
  monday: { is_open: true, open_time: '09:00', close_time: '18:00' },
  tuesday: { is_open: true, open_time: '09:00', close_time: '18:00' },
  wednesday: { is_open: true, open_time: '09:00', close_time: '18:00' },
  thursday: { is_open: true, open_time: '09:00', close_time: '18:00' },
  friday: { is_open: true, open_time: '09:00', close_time: '18:00' },
  saturday: { is_open: true, open_time: '10:00', close_time: '16:00' },
  sunday: { is_open: false },
} as const;

// Rating Labels
export const RATING_LABELS = {
  1: 'Poor',
  2: 'Fair',
  3: 'Good',
  4: 'Very Good',
  5: 'Excellent',
} as const;

// Sort Options
export const SORT_OPTIONS = [
  { value: 'relevance', label: 'Relevance' },
  { value: 'price_asc', label: 'Price: Low to High' },
  { value: 'price_desc', label: 'Price: High to Low' },
  { value: 'rating', label: 'Highest Rated' },
  { value: 'newest', label: 'Newest First' },
  { value: 'popular', label: 'Most Popular' },
] as const;
