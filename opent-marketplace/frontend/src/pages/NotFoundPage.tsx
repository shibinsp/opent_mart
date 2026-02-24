import { Link } from 'react-router-dom';
import { Home, Search, ArrowLeft } from 'lucide-react';
import { Button } from '@components/common/Button';

export default function NotFoundPage() {
  return (
    <div className="flex min-h-[calc(100vh-4rem)] items-center justify-center bg-gray-50 px-4">
      <div className="text-center">
        <div className="mx-auto flex h-24 w-24 items-center justify-center rounded-full bg-primary-100">
          <Search className="h-12 w-12 text-primary-600" />
        </div>
        
        <h1 className="mt-8 text-6xl font-bold text-gray-900">404</h1>
        <h2 className="mt-4 text-2xl font-semibold text-gray-900">
          Page Not Found
        </h2>
        <p className="mx-auto mt-4 max-w-md text-gray-600">
          Sorry, we couldn't find the page you're looking for. It might have been
          moved, deleted, or never existed.
        </p>

        <div className="mt-8 flex flex-col items-center justify-center gap-4 sm:flex-row">
          <Button
            leftIcon={<ArrowLeft className="h-4 w-4" />}
            variant="outline"
            onClick={() => window.history.back()}
          >
            Go Back
          </Button>
          <Link to="/">
            <Button leftIcon={<Home className="h-4 w-4" />}>
              Back to Home
            </Button>
          </Link>
        </div>

        <div className="mt-12 border-t border-gray-200 pt-8">
          <p className="text-sm text-gray-500">
            Looking for something specific?{' '}
            <Link
              to="/products"
              className="font-medium text-primary-600 hover:text-primary-700"
            >
              Browse our products
            </Link>{' '}
            or{' '}
            <Link
              to="/vendors"
              className="font-medium text-primary-600 hover:text-primary-700"
            >
              explore vendors
            </Link>
            .
          </p>
        </div>
      </div>
    </div>
  );
}
