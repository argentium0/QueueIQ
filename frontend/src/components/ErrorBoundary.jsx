import React from 'react';
import { RefreshCw } from 'lucide-react';

export default class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  componentDidCatch(error) {
    console.error('QueueIQ UI error boundary caught:', error);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="flex min-h-screen items-center justify-center bg-canvas px-5 text-ink">
          <div className="panel max-w-md rounded-3xl p-8 text-center">
            <p className="eyebrow text-secondary">QueueIQ</p>
            <h1 className="mt-3 font-display text-3xl font-medium text-secondary">Something went wrong</h1>
            <p className="mt-2 text-sm text-muted">
              An unexpected display issue occurred. Reload to restore your live queue session.
            </p>
            <button
              type="button"
              onClick={() => window.location.reload()}
              className="action mt-6 inline-flex min-h-11 items-center gap-2 rounded-full px-6 text-sm"
            >
              <RefreshCw size={15} aria-hidden="true" /> Reload QueueIQ
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
