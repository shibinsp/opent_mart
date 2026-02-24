// ============================================
// User Types
// ============================================

export type UserRole = 'customer' | 'vendor' | 'admin' | 'delivery_partner';

export type UserStatus = 'active' | 'inactive' | 'suspended' | 'pending_verification';

export interface User {
  id: string;
  phone: string;
  email?: string;
  full_name: string;
  role: UserRole;
  avatar_url?: string;
  is_verified: boolean;
  is_phone_verified: boolean;
  is_email_verified: boolean;
  status: UserStatus;
  date_of_birth?: string;
  gender?: 'male' | 'female' | 'other' | 'prefer_not_to_say';
  created_at: string;
  updated_at: string;
  last_login_at?: string;
  preferred_language: string;
  notification_preferences: NotificationPreferences;
}

export interface NotificationPreferences {
  email: boolean;
  sms: boolean;
  push: boolean;
  order_updates: boolean;
  promotions: boolean;
  delivery_updates: boolean;
}

export interface UserAddress {
  id: string;
  user_id: string;
  type: 'home' | 'work' | 'other';
  label?: string;
  street_address: string;
  apartment?: string;
  city: string;
  state: string;
  postal_code: string;
  country: string;
  latitude?: number;
  longitude?: number;
  is_default: boolean;
  delivery_instructions?: string;
  contact_name?: string;
  contact_phone?: string;
}

// ============================================
// Vendor Types
// ============================================

export type VendorStatus = 'pending' | 'approved' | 'rejected' | 'suspended' | 'inactive';

export type VendorType = 'individual' | 'business' | 'franchise';

export interface Vendor {
  id: string;
  user_id: string;
  business_name: string;
  business_description?: string;
  slug: string;
  type: VendorType;
  status: VendorStatus;
  logo_url?: string;
  banner_url?: string;
  email: string;
  phone: string;
  website?: string;
  address: VendorAddress;
  business_hours: BusinessHours;
  categories: string[];
  rating: number;
  review_count: number;
  total_orders: number;
  is_verified: boolean;
  is_featured: boolean;
  commission_rate: number;
  delivery_fee: number;
  minimum_order_amount: number;
  accepts_pickup: boolean;
  accepts_delivery: boolean;
  estimated_delivery_time: string;
  created_at: string;
  updated_at: string;
}

export interface VendorAddress {
  street_address: string;
  city: string;
  state: string;
  postal_code: string;
  country: string;
  latitude: number;
  longitude: number;
}

export interface BusinessHours {
  [key: string]: DaySchedule;
}

export interface DaySchedule {
  is_open: boolean;
  open_time?: string;
  close_time?: string;
  breaks?: TimeBreak[];
}

export interface TimeBreak {
  start: string;
  end: string;
}

export interface VendorDocument {
  id: string;
  vendor_id: string;
  type: 'business_license' | 'tax_id' | 'identity_proof' | 'address_proof' | 'other';
  name: string;
  file_url: string;
  status: 'pending' | 'verified' | 'rejected';
  uploaded_at: string;
  verified_at?: string;
  rejection_reason?: string;
}

// ============================================
// Product Types
// ============================================

export type ProductStatus = 'draft' | 'active' | 'inactive' | 'out_of_stock';

export interface Product {
  id: string;
  vendor_id: string;
  name: string;
  slug: string;
  description: string;
  short_description?: string;
  sku?: string;
  category_id: string;
  subcategory_id?: string;
  status: ProductStatus;
  base_price: number;
  sale_price?: number;
  cost_price?: number;
  tax_rate: number;
  quantity_available: number;
  quantity_sold: number;
  unit: string;
  weight?: number;
  dimensions?: ProductDimensions;
  images: ProductImage[];
  attributes: ProductAttribute[];
  variants?: ProductVariant[];
  tags: string[];
  is_featured: boolean;
  is_organic?: boolean;
  is_local?: boolean;
  allergens?: string[];
  nutritional_info?: NutritionalInfo;
  preparation_time?: string;
  shelf_life?: string;
  storage_instructions?: string;
  rating: number;
  review_count: number;
  created_at: string;
  updated_at: string;
}

export interface ProductDimensions {
  length: number;
  width: number;
  height: number;
  unit: 'cm' | 'inch' | 'mm';
}

export interface ProductImage {
  id: string;
  url: string;
  alt_text?: string;
  is_primary: boolean;
  sort_order: number;
}

export interface ProductAttribute {
  id: string;
  name: string;
  value: string;
  display_type: 'text' | 'color' | 'image';
}

export interface ProductVariant {
  id: string;
  sku: string;
  name: string;
  options: VariantOption[];
  price: number;
  sale_price?: number;
  quantity_available: number;
  images?: string[];
  is_active: boolean;
}

export interface VariantOption {
  attribute_id: string;
  attribute_name: string;
  value: string;
}

export interface NutritionalInfo {
  serving_size: string;
  calories: number;
  protein: number;
  carbohydrates: number;
  fat: number;
  fiber?: number;
  sugar?: number;
  sodium?: number;
}

// ============================================
// Category Types
// ============================================

export interface Category {
  id: string;
  name: string;
  slug: string;
  description?: string;
  image_url?: string;
  icon?: string;
  parent_id?: string;
  level: number;
  sort_order: number;
  is_active: boolean;
  children?: Category[];
}

// ============================================
// Cart Types
// ============================================

export interface Cart {
  id: string;
  user_id?: string;
  session_id?: string;
  items: CartItem[];
  subtotal: number;
  tax_amount: number;
  delivery_fee: number;
  discount_amount: number;
  total: number;
  vendor_id: string;
  vendor_name: string;
  item_count: number;
  created_at: string;
  updated_at: string;
}

export interface CartItem {
  id: string;
  cart_id: string;
  product_id: string;
  product_name: string;
  product_image?: string;
  variant_id?: string;
  variant_name?: string;
  quantity: number;
  unit_price: number;
  total_price: number;
  special_instructions?: string;
  max_quantity: number;
  is_available: boolean;
}

// ============================================
// Order Types
// ============================================

export type OrderStatus = 
  | 'pending' 
  | 'confirmed' 
  | 'preparing' 
  | 'ready_for_pickup' 
  | 'out_for_delivery' 
  | 'delivered' 
  | 'cancelled' 
  | 'refunded';

export type PaymentStatus = 'pending' | 'processing' | 'completed' | 'failed' | 'refunded' | 'partially_refunded';

export type PaymentMethod = 'cash_on_delivery' | 'credit_card' | 'debit_card' | 'upi' | 'wallet' | 'net_banking';

export type DeliveryType = 'delivery' | 'pickup';

export interface Order {
  id: string;
  order_number: string;
  user_id: string;
  vendor_id: string;
  vendor_name: string;
  status: OrderStatus;
  payment_status: PaymentStatus;
  payment_method: PaymentMethod;
  delivery_type: DeliveryType;
  items: OrderItem[];
  pricing: OrderPricing;
  delivery_address?: UserAddress;
  pickup_details?: PickupDetails;
  delivery_partner_id?: string;
  delivery_tracking?: DeliveryTracking;
  special_instructions?: string;
  estimated_delivery_time?: string;
  actual_delivery_time?: string;
  created_at: string;
  updated_at: string;
  placed_at?: string;
  confirmed_at?: string;
  completed_at?: string;
  cancelled_at?: string;
  cancellation_reason?: string;
}

export interface OrderItem {
  id: string;
  order_id: string;
  product_id: string;
  product_name: string;
  product_image?: string;
  variant_id?: string;
  variant_name?: string;
  quantity: number;
  unit_price: number;
  total_price: number;
  tax_amount: number;
  discount_amount: number;
  special_instructions?: string;
}

export interface OrderPricing {
  subtotal: number;
  tax_amount: number;
  delivery_fee: number;
  platform_fee: number;
  discount_amount: number;
  tip_amount: number;
  total: number;
  currency: string;
}

export interface PickupDetails {
  pickup_code: string;
  pickup_time?: string;
  picked_up_at?: string;
}

export interface DeliveryTracking {
  current_location?: GeoLocation;
  estimated_arrival?: string;
  tracking_events: TrackingEvent[];
}

export interface GeoLocation {
  latitude: number;
  longitude: number;
  accuracy?: number;
  timestamp: string;
}

export interface TrackingEvent {
  status: string;
  description: string;
  location?: string;
  timestamp: string;
}

// ============================================
// Review Types
// ============================================

export interface Review {
  id: string;
  user_id: string;
  user_name: string;
  user_avatar?: string;
  target_type: 'product' | 'vendor' | 'delivery';
  target_id: string;
  order_id?: string;
  rating: number;
  title?: string;
  comment?: string;
  images?: string[];
  is_verified_purchase: boolean;
  helpful_count: number;
  vendor_response?: VendorResponse;
  created_at: string;
  updated_at: string;
}

export interface VendorResponse {
  comment: string;
  responded_at: string;
}

// ============================================
// Notification Types
// ============================================

export type NotificationType = 'order' | 'promotion' | 'system' | 'chat' | 'delivery';

export interface Notification {
  id: string;
  user_id: string;
  type: NotificationType;
  title: string;
  message: string;
  data?: Record<string, unknown>;
  image_url?: string;
  action_url?: string;
  is_read: boolean;
  created_at: string;
}

// ============================================
// Search & Filter Types
// ============================================

export interface SearchFilters {
  query?: string;
  category?: string;
  subcategory?: string;
  vendor?: string;
  min_price?: number;
  max_price?: number;
  rating?: number;
  sort_by?: 'relevance' | 'price_asc' | 'price_desc' | 'rating' | 'newest' | 'popular';
  in_stock?: boolean;
  is_organic?: boolean;
  is_local?: boolean;
  dietary?: string[];
  location?: GeoLocationFilter;
}

export interface GeoLocationFilter {
  latitude: number;
  longitude: number;
  radius: number; // in kilometers
}

// ============================================
// API Response Types
// ============================================

export interface ApiResponse<T> {
  success: boolean;
  data: T;
  message?: string;
  meta?: PaginationMeta;
}

export interface ApiError {
  success: false;
  error: {
    code: string;
    message: string;
    details?: Record<string, string[]>;
  };
}

export interface PaginationMeta {
  current_page: number;
  per_page: number;
  total: number;
  total_pages: number;
  has_next_page: boolean;
  has_prev_page: boolean;
}

export interface PaginatedResponse<T> {
  items: T[];
  meta: PaginationMeta;
}

// ============================================
// Auth Types
// ============================================

export interface LoginCredentials {
  phone: string;
  otp?: string;
  password?: string;
}

export interface RegisterData {
  phone: string;
  full_name: string;
  email?: string;
  role?: UserRole;
}

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  expires_in: number;
  token_type: string;
}

export interface AuthResponse {
  user: User;
  tokens: AuthTokens;
}

// ============================================
// Payment Types
// ============================================

export interface PaymentIntent {
  id: string;
  order_id: string;
  amount: number;
  currency: string;
  status: PaymentStatus;
  client_secret?: string;
  payment_method?: PaymentMethod;
  created_at: string;
}

export interface Wallet {
  id: string;
  user_id: string;
  balance: number;
  currency: string;
  transactions: WalletTransaction[];
}

export interface WalletTransaction {
  id: string;
  wallet_id: string;
  type: 'credit' | 'debit';
  amount: number;
  description: string;
  reference_id?: string;
  reference_type?: string;
  created_at: string;
}
