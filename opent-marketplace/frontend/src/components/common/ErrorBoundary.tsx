import { Component, type ReactNode } from 'react';
import { AlertTriangle, RefreshCw } from 'lucide-react';
import { Button } from './Button';

interface Props {
  children: ReactNode;
  fallback?: ReactNode;
}

interface State {
  hasError: boolean;
  error: Error | null;
}

export class ErrorBoundary extends Component<Props, State> {
  public state: State = {
    hasError: false,
    error: null,
  };

  public static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  public componentDidCatch(error: Error, errorInfo: React.ErrorInfo) {
    console.error('Uncaught error:', error, errorInfo);
    // Here you could also log to an error reporting service like Sentry
  }

  private handleReset = () => {
    this.setState({ hasError: false, error: null });
  };

  private handleReload = () => {
    window.location.reload();
  };

  public render() {
    if (this.state.hasError) {
      if (this.props.fallback) {
        return this.props.fallback;
      }

      return (
        <div className="flex min-h-[400px] flex-col items-center justify-center p-8 text-center">
          <div className="rounded-full bg-danger-50 p-4">
            <AlertTriangle className="h-12 w-12 text-danger-600" />
          </div>
          <h2 className="mt-6 text-2xl font-semibold text-gray-900">
            Something went wrong
          </h2>
          <p className="mt-2 max-w-md text-gray-600">
            We apologize for the inconvenience. An unexpected error has occurred.
          </p>
          {this.state.error && (
            <div className="mt-4 max-w-md rounded-lg bg-gray-50 p-4">
              <p className="text-sm font-mono text-gray-700">
                {this.state.error.message}
              </p>
            </div>
          )}
          <div className="mt-8 flex gap-4">
            <Button
              variant="outline"
              leftIcon={<RefreshCw className="h-4 w-4" />}
              onClick={this.handleReset}
            >
              Try Again
            </Button>
            <Button onClick={this.handleReload}>Reload Page</Button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

// Hook version for functional components
import { useRouteError } from 'react-router-dom';

export function RouteErrorBoundary() {
  const error = useRouteError() as Error;

  return (
    <div className="flex min-h-screen flex-col items-center justify-center p-8 text-center">
      <div className="rounded-full bg-danger-50 p-4">
        <AlertTriangle className="h-12 w-12 text-danger-600" />
      </div>
      <h2 className="mt-6 text-2xl font-semibold text-gray-900">
        Page Error
      </h2>
      <p className="mt-2 max-w-md text-gray-600">
        {error?.message || 'An error occurred while loading this page.'}
      </p>
      <div className="mt-8 flex gap-4">
        <Button variant="outline" onClick={() => window.history.back()}>
          Go Back
        </Button>
        <Button onClick={() => window.location.href = '/'}>
          Go Home
        </Button>
      </div>
    </div>
  );
}
