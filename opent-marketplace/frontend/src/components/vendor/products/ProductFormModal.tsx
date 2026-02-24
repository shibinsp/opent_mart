import { useState, useCallback } from 'react';
import { Dialog, Transition } from '@headlessui/react';
import { Fragment } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { cn } from '@utils/cn';
import { Button } from '@components/common/Button';
import { Input } from '@components/common/Input';
import {
  X,
  Upload,
  ImageIcon,
  Plus,
  Trash2,
  Tag,
  Package,
  Weight,
} from 'lucide-react';
import type { Product, ProductVariant, Category } from '@/types/index';

const productSchema = z.object({
  name: z.string().min(2, 'Product name is required'),
  description: z.string().min(10, 'Description must be at least 10 characters'),
  short_description: z.string().max(150, 'Short description must be less than 150 characters').optional(),
  sku: z.string().optional(),
  category_id: z.string().min(1, 'Category is required'),
  base_price: z.number().min(0, 'Price must be positive'),
  sale_price: z.number().min(0).optional().or(z.literal('')),
  cost_price: z.number().min(0).optional().or(z.literal('')),
  tax_rate: z.number().min(0).max(100).default(0),
  quantity_available: z.number().min(0, 'Stock quantity must be positive'),
  unit: z.string().min(1, 'Unit is required'),
  weight: z.number().min(0).optional().or(z.literal('')),
  tags: z.string().optional(),
  is_featured: z.boolean().default(false),
  is_organic: z.boolean().default(false),
  is_local: z.boolean().default(false),
  preparation_time: z.string().optional(),
  shelf_life: z.string().optional(),
  storage_instructions: z.string().optional(),
});

type ProductFormData = z.infer<typeof productSchema>;

interface ProductFormModalProps {
  product: Product | null;
  categories: Category[];
  isOpen: boolean;
  onClose: () => void;
  onSave: (data: ProductFormData & { images: string[]; variants: ProductVariant[] }) => void;
}

interface VariantForm {
  id?: string;
  name: string;
  sku: string;
  price: number;
  sale_price?: number;
  quantity_available: number;
  options: { attribute_name: string; value: string }[];
}

export function ProductFormModal({
  product,
  categories,
  isOpen,
  onClose,
  onSave,
}: ProductFormModalProps) {
  const [images, setImages] = useState<string[]>(product?.images.map((i) => i.url) || []);
  const [isDragging, setIsDragging] = useState(false);
  const [variants, setVariants] = useState<VariantForm[]>([]);
  const [activeTab, setActiveTab] = useState<'basic' | 'pricing' | 'inventory' | 'variants'>('basic');

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },

  } = useForm<ProductFormData>({
    resolver: zodResolver(productSchema),
    defaultValues: {
      name: product?.name || '',
      description: product?.description || '',
      short_description: product?.short_description || '',
      sku: product?.sku || '',
      category_id: product?.category_id || '',
      base_price: product?.base_price || 0,
      sale_price: product?.sale_price || '',
      cost_price: product?.cost_price || '',
      tax_rate: product?.tax_rate || 0,
      quantity_available: product?.quantity_available || 0,
      unit: product?.unit || 'piece',
      weight: product?.weight || '',
      tags: product?.tags?.join(', ') || '',
      is_featured: product?.is_featured || false,
      is_organic: product?.is_organic || false,
      is_local: product?.is_local || false,
      preparation_time: product?.preparation_time || '',
      shelf_life: product?.shelf_life || '',
      storage_instructions: product?.storage_instructions || '',
    },
  });

  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);

    const files = Array.from(e.dataTransfer.files);
    handleImageUpload(files);
  }, []);

  const handleImageUpload = (files: FileList | File[]) => {
    const fileArray = Array.from(files);
    fileArray.forEach((file) => {
      if (file.type.startsWith('image/')) {
        const reader = new FileReader();
        reader.onload = (e) => {
          setImages((prev) => [...prev, e.target?.result as string]);
        };
        reader.readAsDataURL(file);
      }
    });
  };

  const removeImage = (index: number) => {
    setImages((prev) => prev.filter((_, i) => i !== index));
  };

  const addVariant = () => {
    setVariants((prev) => [
      ...prev,
      {
        name: '',
        sku: '',
        price: 0,
        quantity_available: 0,
        options: [{ attribute_name: 'Size', value: '' }],
      },
    ]);
  };

  const removeVariant = (index: number) => {
    setVariants((prev) => prev.filter((_, i) => i !== index));
  };

  const updateVariant = (index: number, field: keyof VariantForm, value: unknown) => {
    setVariants((prev) =>
      prev.map((v, i) => (i === index ? { ...v, [field]: value } : v))
    );
  };

  const addVariantOption = (variantIndex: number) => {
    setVariants((prev) =>
      prev.map((v, i) =>
        i === variantIndex
          ? { ...v, options: [...v.options, { attribute_name: '', value: '' }] }
          : v
      )
    );
  };

  const updateVariantOption = (
    variantIndex: number,
    optionIndex: number,
    field: 'attribute_name' | 'value',
    value: string
  ) => {
    setVariants((prev) =>
      prev.map((v, i) =>
        i === variantIndex
          ? {
              ...v,
              options: v.options.map((o, j) =>
                j === optionIndex ? { ...o, [field]: value } : o
              ),
            }
          : v
      )
    );
  };

  const onSubmit = (data: ProductFormData) => {
    onSave({
      ...data,
      images,
      variants: variants as ProductVariant[],
    });
    onClose();
  };

  const tabs = [
    { id: 'basic', label: 'Basic Info' },
    { id: 'pricing', label: 'Pricing' },
    { id: 'inventory', label: 'Inventory' },
    { id: 'variants', label: 'Variants' },
  ] as const;

  return (
    <Transition appear show={isOpen} as={Fragment}>
      <Dialog as="div" className="relative z-50" onClose={onClose}>
        <Transition.Child
          as={Fragment}
          enter="ease-out duration-300"
          enterFrom="opacity-0"
          enterTo="opacity-100"
          leave="ease-in duration-200"
          leaveFrom="opacity-100"
          leaveTo="opacity-0"
        >
          <div className="fixed inset-0 bg-black/50" />
        </Transition.Child>

        <div className="fixed inset-0 overflow-y-auto">
          <div className="flex min-h-full items-center justify-center p-4">
            <Transition.Child
              as={Fragment}
              enter="ease-out duration-300"
              enterFrom="opacity-0 scale-95"
              enterTo="opacity-100 scale-100"
              leave="ease-in duration-200"
              leaveFrom="opacity-100 scale-100"
              leaveTo="opacity-0 scale-95"
            >
              <Dialog.Panel className="w-full max-w-4xl transform overflow-hidden rounded-2xl bg-white shadow-xl transition-all">
                {/* Header */}
                <div className="flex items-center justify-between border-b border-gray-100 px-6 py-4">
                  <Dialog.Title className="text-xl font-semibold text-gray-900">
                    {product ? 'Edit Product' : 'Add New Product'}
                  </Dialog.Title>
                  <button
                    onClick={onClose}
                    className="rounded-lg p-2 text-gray-400 hover:bg-gray-100 hover:text-gray-600"
                  >
                    <X className="h-5 w-5" />
                  </button>
                </div>

                {/* Tabs */}
                <div className="border-b border-gray-100">
                  <div className="flex gap-1 px-6">
                    {tabs.map((tab) => (
                      <button
                        key={tab.id}
                        onClick={() => setActiveTab(tab.id)}
                        className={cn(
                          'border-b-2 px-4 py-3 text-sm font-medium transition-colors',
                          activeTab === tab.id
                            ? 'border-primary-500 text-primary-600'
                            : 'border-transparent text-gray-500 hover:text-gray-700'
                        )}
                      >
                        {tab.label}
                      </button>
                    ))}
                  </div>
                </div>

                <form onSubmit={handleSubmit(onSubmit)}>
                  <div className="max-h-[60vh] overflow-y-auto p-6">
                    {/* Basic Info Tab */}
                    {activeTab === 'basic' && (
                      <div className="space-y-6">
                        {/* Image Upload */}
                        <div>
                          <label className="mb-2 block text-sm font-medium text-gray-700">
                            Product Images
                          </label>
                          <div
                            onDragOver={handleDragOver}
                            onDragLeave={handleDragLeave}
                            onDrop={handleDrop}
                            className={cn(
                              'rounded-xl border-2 border-dashed p-8 text-center transition-colors',
                              isDragging
                                ? 'border-primary-500 bg-primary-50'
                                : 'border-gray-300 hover:border-gray-400'
                            )}
                          >
                            <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-gray-100">
                              <Upload className="h-6 w-6 text-gray-600" />
                            </div>
                            <p className="mt-4 text-sm font-medium text-gray-900">
                              Drag and drop images here
                            </p>
                            <p className="mt-1 text-sm text-gray-500">or click to browse</p>
                            <input
                              type="file"
                              accept="image/*"
                              multiple
                              onChange={(e) => e.target.files && handleImageUpload(e.target.files)}
                              className="hidden"
                              id="image-upload"
                            />
                            <label htmlFor="image-upload">
                              <Button type="button" variant="outline" size="sm" className="mt-4">
                                <ImageIcon className="mr-2 h-4 w-4" />
                                Select Images
                              </Button>
                            </label>
                          </div>

                          {/* Image Preview */}
                          {images.length > 0 && (
                            <div className="mt-4 flex flex-wrap gap-4">
                              {images.map((image, index) => (
                                <div key={index} className="relative">
                                  <img
                                    src={image}
                                    alt={`Preview ${index + 1}`}
                                    className="h-24 w-24 rounded-lg object-cover"
                                  />
                                  <button
                                    type="button"
                                    onClick={() => removeImage(index)}
                                    className="absolute -right-2 -top-2 flex h-6 w-6 items-center justify-center rounded-full bg-red-500 text-white shadow-sm hover:bg-red-600"
                                  >
                                    <X className="h-3 w-3" />
                                  </button>
                                </div>
                              ))}
                            </div>
                          )}
                        </div>

                        <div className="grid gap-6 sm:grid-cols-2">
                          <div className="sm:col-span-2">
                            <Input
                              label="Product Name"
                              {...register('name')}
                              error={errors.name?.message}
                              placeholder="Enter product name"
                            />
                          </div>

                          <div className="sm:col-span-2">
                            <label className="mb-2 block text-sm font-medium text-gray-700">
                              Description
                            </label>
                            <textarea
                              {...register('description')}
                              rows={4}
                              className={cn(
                                'w-full rounded-lg border px-3 py-2 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20',
                                errors.description
                                  ? 'border-danger-300 focus:border-danger-500 focus:ring-danger-500/20'
                                  : 'border-gray-300'
                              )}
                              placeholder="Describe your product..."
                            />
                            {errors.description && (
                              <p className="mt-1 text-sm text-danger-600">
                                {errors.description.message}
                              </p>
                            )}
                          </div>

                          <div>
                            <Input
                              label="Short Description"
                              {...register('short_description')}
                              error={errors.short_description?.message}
                              placeholder="Brief product summary"
                            />
                          </div>

                          <div>
                            <Input
                              label="SKU (Optional)"
                              {...register('sku')}
                              placeholder="e.g., PROD-001"
                            />
                          </div>

                          <div>
                            <label className="mb-2 block text-sm font-medium text-gray-700">
                              Category
                            </label>
                            <select
                              {...register('category_id')}
                              className={cn(
                                'h-10 w-full rounded-lg border px-3 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20',
                                errors.category_id ? 'border-danger-300' : 'border-gray-300'
                              )}
                            >
                              <option value="">Select a category</option>
                              {categories.map((category) => (
                                <option key={category.id} value={category.id}>
                                  {category.name}
                                </option>
                              ))}
                            </select>
                            {errors.category_id && (
                              <p className="mt-1 text-sm text-danger-600">
                                {errors.category_id.message}
                              </p>
                            )}
                          </div>

                          <div>
                            <Input
                              label="Tags (comma separated)"
                              {...register('tags')}
                              placeholder="e.g., fresh, organic, local"
                            />
                          </div>
                        </div>

                        {/* Checkboxes */}
                        <div className="flex flex-wrap gap-4">
                          <label className="flex items-center gap-2">
                            <input
                              type="checkbox"
                              {...register('is_featured')}
                              className="h-4 w-4 rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                            />
                            <span className="text-sm text-gray-700">Featured Product</span>
                          </label>
                          <label className="flex items-center gap-2">
                            <input
                              type="checkbox"
                              {...register('is_organic')}
                              className="h-4 w-4 rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                            />
                            <span className="text-sm text-gray-700">Organic</span>
                          </label>
                          <label className="flex items-center gap-2">
                            <input
                              type="checkbox"
                              {...register('is_local')}
                              className="h-4 w-4 rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                            />
                            <span className="text-sm text-gray-700">Local Produce</span>
                          </label>
                        </div>
                      </div>
                    )}

                    {/* Pricing Tab */}
                    {activeTab === 'pricing' && (
                      <div className="space-y-6">
                        <div className="grid gap-6 sm:grid-cols-2">
                          <div>
                            <Input
                              label="Base Price (₹)"
                              type="number"
                              step="0.01"
                              {...register('base_price', { valueAsNumber: true })}
                              error={errors.base_price?.message}
                              leftIcon={<Tag className="h-4 w-4" />}
                            />
                          </div>

                          <div>
                            <Input
                              label="Sale Price (₹) (Optional)"
                              type="number"
                              step="0.01"
                              {...register('sale_price', { valueAsNumber: true })}
                              error={errors.sale_price?.message}
                              helperText="Leave empty if no discount"
                            />
                          </div>

                          <div>
                            <Input
                              label="Cost Price (₹) (Optional)"
                              type="number"
                              step="0.01"
                              {...register('cost_price', { valueAsNumber: true })}
                              error={errors.cost_price?.message}
                              helperText="For profit calculation"
                            />
                          </div>

                          <div>
                            <Input
                              label="Tax Rate (%)"
                              type="number"
                              step="0.01"
                              {...register('tax_rate', { valueAsNumber: true })}
                              error={errors.tax_rate?.message}
                            />
                          </div>
                        </div>
                      </div>
                    )}

                    {/* Inventory Tab */}
                    {activeTab === 'inventory' && (
                      <div className="space-y-6">
                        <div className="grid gap-6 sm:grid-cols-2">
                          <div>
                            <Input
                              label="Stock Quantity"
                              type="number"
                              {...register('quantity_available', { valueAsNumber: true })}
                              error={errors.quantity_available?.message}
                              leftIcon={<Package className="h-4 w-4" />}
                            />
                          </div>

                          <div>
                            <label className="mb-2 block text-sm font-medium text-gray-700">
                              Unit
                            </label>
                            <select
                              {...register('unit')}
                              className="h-10 w-full rounded-lg border border-gray-300 px-3 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
                            >
                              <option value="piece">Piece</option>
                              <option value="kg">Kilogram (kg)</option>
                              <option value="g">Gram (g)</option>
                              <option value="l">Liter (L)</option>
                              <option value="ml">Milliliter (ml)</option>
                              <option value="pack">Pack</option>
                              <option value="box">Box</option>
                              <option value="dozen">Dozen</option>
                            </select>
                          </div>

                          <div>
                            <Input
                              label="Weight (kg) (Optional)"
                              type="number"
                              step="0.01"
                              {...register('weight', { valueAsNumber: true })}
                              leftIcon={<Weight className="h-4 w-4" />}
                            />
                          </div>

                          <div>
                            <Input
                              label="Preparation Time (Optional)"
                              {...register('preparation_time')}
                              placeholder="e.g., 15 mins"
                            />
                          </div>

                          <div>
                            <Input
                              label="Shelf Life (Optional)"
                              {...register('shelf_life')}
                              placeholder="e.g., 7 days"
                            />
                          </div>

                          <div className="sm:col-span-2">
                            <label className="mb-2 block text-sm font-medium text-gray-700">
                              Storage Instructions
                            </label>
                            <textarea
                              {...register('storage_instructions')}
                              rows={3}
                              className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
                              placeholder="e.g., Keep refrigerated at 4°C"
                            />
                          </div>
                        </div>
                      </div>
                    )}

                    {/* Variants Tab */}
                    {activeTab === 'variants' && (
                      <div className="space-y-6">
                        <div className="flex items-center justify-between">
                          <h3 className="text-sm font-medium text-gray-700">Product Variants</h3>
                          <Button type="button" variant="outline" size="sm" onClick={addVariant}>
                            <Plus className="mr-2 h-4 w-4" />
                            Add Variant
                          </Button>
                        </div>

                        {variants.length === 0 ? (
                          <div className="rounded-xl border border-dashed border-gray-300 p-8 text-center">
                            <Package className="mx-auto h-12 w-12 text-gray-400" />
                            <h3 className="mt-4 text-lg font-medium text-gray-900">
                              No variants yet
                            </h3>
                            <p className="mt-1 text-sm text-gray-500">
                              Add variants for different sizes, colors, or options
                            </p>
                            <Button
                              type="button"
                              variant="outline"
                              size="sm"
                              className="mt-4"
                              onClick={addVariant}
                            >
                              <Plus className="mr-2 h-4 w-4" />
                              Add First Variant
                            </Button>
                          </div>
                        ) : (
                          <div className="space-y-4">
                            {variants.map((variant, variantIndex) => (
                              <div
                                key={variantIndex}
                                className="rounded-xl border border-gray-200 p-4"
                              >
                                <div className="mb-4 flex items-center justify-between">
                                  <h4 className="font-medium text-gray-900">
                                    Variant {variantIndex + 1}
                                  </h4>
                                  <button
                                    type="button"
                                    onClick={() => removeVariant(variantIndex)}
                                    className="text-gray-400 hover:text-red-600"
                                  >
                                    <Trash2 className="h-4 w-4" />
                                  </button>
                                </div>

                                <div className="grid gap-4 sm:grid-cols-2">
                                  <input
                                    type="text"
                                    placeholder="Variant Name"
                                    value={variant.name}
                                    onChange={(e) =>
                                      updateVariant(variantIndex, 'name', e.target.value)
                                    }
                                    className="h-10 rounded-lg border border-gray-300 px-3 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
                                  />
                                  <input
                                    type="text"
                                    placeholder="SKU"
                                    value={variant.sku}
                                    onChange={(e) =>
                                      updateVariant(variantIndex, 'sku', e.target.value)
                                    }
                                    className="h-10 rounded-lg border border-gray-300 px-3 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
                                  />
                                  <input
                                    type="number"
                                    placeholder="Price"
                                    value={variant.price}
                                    onChange={(e) =>
                                      updateVariant(variantIndex, 'price', parseFloat(e.target.value))
                                    }
                                    className="h-10 rounded-lg border border-gray-300 px-3 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
                                  />
                                  <input
                                    type="number"
                                    placeholder="Stock Quantity"
                                    value={variant.quantity_available}
                                    onChange={(e) =>
                                      updateVariant(
                                        variantIndex,
                                        'quantity_available',
                                        parseInt(e.target.value)
                                      )
                                    }
                                    className="h-10 rounded-lg border border-gray-300 px-3 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
                                  />
                                </div>

                                {/* Variant Options */}
                                <div className="mt-4">
                                  <div className="mb-2 flex items-center justify-between">
                                    <span className="text-sm font-medium text-gray-700">
                                      Options
                                    </span>
                                    <button
                                      type="button"
                                      onClick={() => addVariantOption(variantIndex)}
                                      className="text-sm text-primary-600 hover:text-primary-700"
                                    >
                                      + Add Option
                                    </button>
                                  </div>
                                  {variant.options.map((option, optionIndex) => (
                                    <div key={optionIndex} className="mb-2 flex gap-2">
                                      <input
                                        type="text"
                                        placeholder="Attribute (e.g., Size)"
                                        value={option.attribute_name}
                                        onChange={(e) =>
                                          updateVariantOption(
                                            variantIndex,
                                            optionIndex,
                                            'attribute_name',
                                            e.target.value
                                          )
                                        }
                                        className="flex-1 rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
                                      />
                                      <input
                                        type="text"
                                        placeholder="Value (e.g., Large)"
                                        value={option.value}
                                        onChange={(e) =>
                                          updateVariantOption(
                                            variantIndex,
                                            optionIndex,
                                            'value',
                                            e.target.value
                                          )
                                        }
                                        className="flex-1 rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-primary-500 focus:outline-none focus:ring-2 focus:ring-primary-500/20"
                                      />
                                    </div>
                                  ))}
                                </div>
                              </div>
                            ))}
                          </div>
                        )}
                      </div>
                    )}
                  </div>

                  {/* Footer */}
                  <div className="flex items-center justify-end gap-3 border-t border-gray-100 px-6 py-4">
                    <Button type="button" variant="outline" onClick={onClose}>
                      Cancel
                    </Button>
                    <Button type="submit" isLoading={isSubmitting}>
                      {product ? 'Save Changes' : 'Create Product'}
                    </Button>
                  </div>
                </form>
              </Dialog.Panel>
            </Transition.Child>
          </div>
        </div>
      </Dialog>
    </Transition>
  );
}

export default ProductFormModal;
