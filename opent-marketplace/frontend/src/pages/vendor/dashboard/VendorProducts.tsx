import { useState } from 'react';
import { Plus } from 'lucide-react';
import { VendorSidebar, ProductTable, ProductFormModal } from '@components/vendor';
import { Button } from '@components/common/Button';
import type { Product, Category } from '@types/index';

// Mock categories
const mockCategories: Category[] = [
  { id: 'c1', name: 'Fresh Produce', slug: 'fresh-produce', level: 1, sort_order: 1, is_active: true },
  { id: 'c2', name: 'Dairy & Eggs', slug: 'dairy-eggs', level: 1, sort_order: 2, is_active: true },
  { id: 'c3', name: 'Bakery', slug: 'bakery', level: 1, sort_order: 3, is_active: true },
  { id: 'c4', name: 'Beverages', slug: 'beverages', level: 1, sort_order: 4, is_active: true },
  { id: 'c5', name: 'Snacks', slug: 'snacks', level: 1, sort_order: 5, is_active: true },
];

// Mock products
const mockProducts: Product[] = [
  {
    id: '1',
    vendor_id: 'v1',
    name: 'Organic Bananas',
    slug: 'organic-bananas',
    description: 'Fresh organic bananas sourced from local farms. Rich in potassium and perfect for a healthy snack.',
    short_description: 'Fresh organic bananas from local farms',
    sku: 'BAN-001',
    category_id: 'c1',
    status: 'active',
    base_price: 60,
    sale_price: 55,
    cost_price: 40,
    tax_rate: 5,
    quantity_available: 45,
    quantity_sold: 120,
    unit: 'dozen',
    weight: 1,
    images: [],
    attributes: [],
    tags: ['organic', 'fruit', 'healthy'],
    is_featured: true,
    is_organic: true,
    rating: 4.5,
    review_count: 23,
    created_at: '2024-01-01T00:00:00Z',
    updated_at: '2024-01-15T10:00:00Z',
  },
  {
    id: '2',
    vendor_id: 'v1',
    name: 'Fresh Milk 1L',
    slug: 'fresh-milk-1l',
    description: 'Farm fresh cow milk, pasteurized and packed with essential nutrients.',
    short_description: 'Farm fresh cow milk',
    sku: 'MLK-001',
    category_id: 'c2',
    status: 'active',
    base_price: 80,
    quantity_available: 3,
    quantity_sold: 500,
    unit: 'liter',
    images: [],
    attributes: [],
    tags: ['dairy', 'fresh', 'daily'],
    is_featured: false,
    shelf_life: '3 days',
    storage_instructions: 'Keep refrigerated at 4°C',
    rating: 4.8,
    review_count: 45,
    created_at: '2024-01-01T00:00:00Z',
    updated_at: '2024-01-15T10:00:00Z',
  },
  {
    id: '3',
    vendor_id: 'v1',
    name: 'Sourdough Bread',
    slug: 'sourdough-bread',
    description: 'Artisan sourdough bread made with traditional fermentation methods. Crispy crust and soft interior.',
    short_description: 'Artisan sourdough bread',
    sku: 'BRD-001',
    category_id: 'c3',
    status: 'out_of_stock',
    base_price: 150,
    quantity_available: 0,
    quantity_sold: 89,
    unit: 'piece',
    weight: 0.5,
    images: [],
    attributes: [],
    tags: ['bakery', 'artisan', 'fresh'],
    is_featured: true,
    shelf_life: '2 days',
    rating: 4.7,
    review_count: 18,
    created_at: '2024-01-01T00:00:00Z',
    updated_at: '2024-01-15T10:00:00Z',
  },
  {
    id: '4',
    vendor_id: 'v1',
    name: 'Vegetable Box',
    slug: 'vegetable-box',
    description: 'Assorted fresh vegetables box containing seasonal vegetables. Perfect for a family of 4.',
    short_description: 'Assorted fresh vegetables box',
    sku: 'VEG-BOX-001',
    category_id: 'c1',
    status: 'active',
    base_price: 450,
    sale_price: 399,
    quantity_available: 12,
    quantity_sold: 45,
    unit: 'box',
    images: [],
    attributes: [],
    tags: ['vegetables', 'bundle', 'fresh'],
    is_featured: true,
    is_organic: true,
    rating: 4.6,
    review_count: 12,
    created_at: '2024-01-01T00:00:00Z',
    updated_at: '2024-01-15T10:00:00Z',
  },
  {
    id: '5',
    vendor_id: 'v1',
    name: 'Free Range Eggs',
    slug: 'free-range-eggs',
    description: 'Farm fresh free-range eggs from happy hens. Pack of 12.',
    short_description: 'Free-range eggs pack of 12',
    sku: 'EGG-001',
    category_id: 'c2',
    status: 'active',
    base_price: 120,
    quantity_available: 8,
    quantity_sold: 200,
    unit: 'dozen',
    images: [],
    attributes: [],
    tags: ['eggs', 'free-range', 'organic'],
    is_featured: false,
    shelf_life: '15 days',
    rating: 4.9,
    review_count: 34,
    created_at: '2024-01-01T00:00:00Z',
    updated_at: '2024-01-15T10:00:00Z',
  },
  {
    id: '6',
    vendor_id: 'v1',
    name: 'Artisan Cheese',
    slug: 'artisan-cheese',
    description: 'Handcrafted artisan cheese aged to perfection. Rich flavor and creamy texture.',
    short_description: 'Handcrafted artisan cheese',
    sku: 'CHS-001',
    category_id: 'c2',
    status: 'draft',
    base_price: 350,
    quantity_available: 5,
    quantity_sold: 0,
    unit: 'piece',
    weight: 0.25,
    images: [],
    attributes: [],
    tags: ['cheese', 'artisan', 'dairy'],
    is_featured: false,
    shelf_life: '30 days',
    storage_instructions: 'Keep refrigerated',
    rating: 0,
    review_count: 0,
    created_at: '2024-01-10T00:00:00Z',
    updated_at: '2024-01-15T10:00:00Z',
  },
];

const mockVendor = {
  name: "Fresh Mart",
  avatar: undefined,
  isOnline: true,
};

export default function VendorProducts() {
  const [isOnline, setIsOnline] = useState(mockVendor.isOnline);
  const [products, setProducts] = useState<Product[]>(mockProducts);
  const [selectedProduct, setSelectedProduct] = useState<Product | null>(null);
  const [isFormModalOpen, setIsFormModalOpen] = useState(false);

  const handleEdit = (product: Product) => {
    setSelectedProduct(product);
    setIsFormModalOpen(true);
  };

  const handleDelete = (productIds: string[]) => {
    console.log('Delete products:', productIds);
    // Delete products logic here
    setProducts((prev) => prev.filter((p) => !productIds.includes(p.id)));
  };

  const handleToggleActive = (productIds: string[], active: boolean) => {
    console.log('Toggle active:', productIds, active);
    // Toggle active status logic here
  };

  const handleSaveProduct = (data: unknown) => {
    console.log('Save product:', data);
    // Save product logic here
    setIsFormModalOpen(false);
    setSelectedProduct(null);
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
              <h1 className="text-2xl font-bold text-gray-900">Products</h1>
              <p className="mt-1 text-gray-600">Manage your product catalog and inventory</p>
            </div>
            <Button
              onClick={() => {
                setSelectedProduct(null);
                setIsFormModalOpen(true);
              }}
            >
              <Plus className="mr-2 h-4 w-4" />
              Add Product
            </Button>
          </div>

          {/* Products Table */}
          <div className="mt-8">
            <ProductTable
              products={products}
              onEdit={handleEdit}
              onDelete={handleDelete}
              onToggleActive={handleToggleActive}
            />
          </div>
        </div>
      </main>

      {/* Product Form Modal */}
      <ProductFormModal
        product={selectedProduct}
        categories={mockCategories}
        isOpen={isFormModalOpen}
        onClose={() => {
          setIsFormModalOpen(false);
          setSelectedProduct(null);
        }}
        onSave={handleSaveProduct}
      />
    </div>
  );
}
