import { useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { Heart, Share2, Minus, Plus, Star, Truck, Shield, RotateCcw } from 'lucide-react';
import { Button } from '@components/common/Button';
import { useProduct } from '@hooks/useProducts';
import { useCart } from '@hooks/useCart';
import { SkeletonText } from '@components/common/LoadingSpinner';
import { formatCurrency } from '@utils/format';
import { cn } from '@utils/cn';

export default function ProductDetailPage() {
  const { slug } = useParams<{ slug: string }>();
  const [quantity, setQuantity] = useState(1);
  const [selectedImage, setSelectedImage] = useState(0);
  const [isFavorite, setIsFavorite] = useState(false);

  const { data: product, isLoading } = useProduct(slug || '');
  const { addToCart } = useCart();

  if (isLoading) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        <div className="grid gap-8 lg:grid-cols-2">
          <div className="aspect-square rounded-xl bg-gray-200" />
          <div className="space-y-4">
            <SkeletonText lines={6} />
          </div>
        </div>
      </div>
    );
  }

  if (!product?.data) {
    return (
      <div className="mx-auto max-w-7xl px-4 py-16 text-center sm:px-6 lg:px-8">
        <h1 className="text-2xl font-bold text-gray-900">Product not found</h1>
        <Link to="/products" className="mt-4 inline-block text-primary-600 hover:underline">
          Browse products
        </Link>
      </div>
    );
  }

  const p = product.data;
  const images = p.images?.length > 0 ? p.images : [{ url: '/placeholder-product.jpg' }];

  const handleAddToCart = () => {
    addToCart({
      productId: p.id,
      quantity,
    });
  };

  return (
    <div className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
      <div className="grid gap-8 lg:grid-cols-2">
        {/* Images */}
        <div className="space-y-4">
          <div className="aspect-square overflow-hidden rounded-xl bg-gray-100">
            <img
              src={images[selectedImage]?.url}
              alt={p.name}
              className="h-full w-full object-cover"
            />
          </div>
          {images.length > 1 && (
            <div className="flex gap-2 overflow-x-auto">
              {images.map((image: any, index: number) => (
                <button
                  key={image.id || index}
                  onClick={() => setSelectedImage(index)}
                  className={cn(
                    'h-20 w-20 shrink-0 overflow-hidden rounded-lg border-2',
                    selectedImage === index
                      ? 'border-primary-600'
                      : 'border-transparent'
                  )}
                >
                  <img
                    src={image.url}
                    alt={image.alt_text || p.name}
                    className="h-full w-full object-cover"
                  />
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Info */}
        <div className="space-y-6">
          {/* Header */}
          <div>
            <Link
              to={`/vendors/${p.vendor_id}`}
              className="text-sm text-primary-600 hover:underline"
            >
              {p.vendor_name}
            </Link>
            <h1 className="mt-2 text-3xl font-bold text-gray-900">{p.name}</h1>
            <div className="mt-2 flex items-center gap-4">
              {p.rating > 0 && (
                <span className="flex items-center gap-1 text-sm">
                  <Star className="h-4 w-4 fill-yellow-400 text-yellow-400" />
                  {p.rating.toFixed(1)} ({p.review_count} reviews)
                </span>
              )}
              <span
                className={cn(
                  'text-sm',
                  p.quantity_available > 0 ? 'text-green-600' : 'text-red-600'
                )}
              >
                {p.quantity_available > 0 ? 'In Stock' : 'Out of Stock'}
              </span>
            </div>
          </div>

          {/* Price */}
          <div className="flex items-baseline gap-3">
            <span className="text-3xl font-bold text-gray-900">
              {formatCurrency(p.sale_price || p.base_price)}
            </span>
            {p.sale_price && (
              <span className="text-xl text-gray-400 line-through">
                {formatCurrency(p.base_price)}
              </span>
            )}
          </div>

          {/* Description */}
          <p className="text-gray-600">{p.description}</p>

          {/* Quantity */}
          <div className="flex items-center gap-4">
            <span className="text-sm font-medium text-gray-700">Quantity:</span>
            <div className="flex items-center gap-2">
              <button
                onClick={() => setQuantity(Math.max(1, quantity - 1))}
                className="rounded-lg border border-gray-300 p-2 hover:bg-gray-50"
                disabled={quantity <= 1}
              >
                <Minus className="h-4 w-4" />
              </button>
              <span className="w-12 text-center font-medium">{quantity}</span>
              <button
                onClick={() =>
                  setQuantity(Math.min(p.quantity_available, quantity + 1))
                }
                className="rounded-lg border border-gray-300 p-2 hover:bg-gray-50"
                disabled={quantity >= p.quantity_available}
              >
                <Plus className="h-4 w-4" />
              </button>
            </div>
          </div>

          {/* Actions */}
          <div className="flex gap-4">
            <Button
              size="lg"
              fullWidth
              onClick={handleAddToCart}
              disabled={p.quantity_available === 0}
            >
              Add to Cart
            </Button>
            <button
              onClick={() => setIsFavorite(!isFavorite)}
              className={cn(
                'rounded-lg border p-3 transition-colors',
                isFavorite
                  ? 'border-red-200 bg-red-50 text-red-500'
                  : 'border-gray-300 text-gray-400 hover:text-gray-600'
              )}
            >
              <Heart className={cn('h-6 w-6', isFavorite && 'fill-current')} />
            </button>
            <button className="rounded-lg border border-gray-300 p-3 text-gray-400 hover:text-gray-600">
              <Share2 className="h-6 w-6" />
            </button>
          </div>

          {/* Features */}
          <div className="grid grid-cols-3 gap-4 border-t border-gray-100 pt-6">
            <div className="text-center">
              <Truck className="mx-auto h-6 w-6 text-primary-600" />
              <p className="mt-2 text-xs text-gray-600">Fast Delivery</p>
            </div>
            <div className="text-center">
              <Shield className="mx-auto h-6 w-6 text-primary-600" />
              <p className="mt-2 text-xs text-gray-600">Secure Payment</p>
            </div>
            <div className="text-center">
              <RotateCcw className="mx-auto h-6 w-6 text-primary-600" />
              <p className="mt-2 text-xs text-gray-600">Easy Returns</p>
            </div>
          </div>

          {/* Tags */}
          {p.tags?.length > 0 && (
            <div className="flex flex-wrap gap-2">
              {p.tags.map((tag: string) => (
                <span
                  key={tag}
                  className="rounded-full bg-gray-100 px-3 py-1 text-xs text-gray-600"
                >
                  {tag}
                </span>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
