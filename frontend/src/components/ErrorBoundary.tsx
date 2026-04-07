import React from 'react';

interface Props {
  children: React.ReactNode;
}

interface State {
  hasError: boolean;
  error: Error | null;
}

class ErrorBoundary extends React.Component<Props, State> {
  constructor(props: Props) {
    super(props);
    this.state = { hasError: false, error: null };
  }

  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  componentDidCatch(error: Error, info: React.ErrorInfo) {
    console.error('ErrorBoundary caught:', error, info);
  }

  handleReload = () => {
    window.location.reload();
  };

  handleGoHome = () => {
    window.location.href = '/dashboard';
  };

  render() {
    if (this.state.hasError) {
      return (
        <div className="error-boundary fade-in">
          <div className="error-boundary-content">
            <div className="icon">⚠️</div>
            <h1>Something went wrong</h1>
            <p>
              An unexpected error occurred. This has been logged automatically.
              Please try refreshing the page or return to the dashboard.
            </p>
            {this.state.error && (
              <div style={{
                padding: '12px 16px',
                borderRadius: 'var(--radius-md)',
                background: 'var(--risk-high-bg)',
                border: '1px solid rgba(239,68,68,0.2)',
                fontSize: '0.82rem',
                color: 'var(--risk-high)',
                fontFamily: 'monospace',
                textAlign: 'left',
                marginBottom: '24px',
                maxHeight: '120px',
                overflow: 'auto',
              }}>
                {this.state.error.message}
              </div>
            )}
            <div style={{ display: 'flex', gap: '12px', justifyContent: 'center' }}>
              <button className="btn btn-secondary" onClick={this.handleGoHome}>
                ← Dashboard
              </button>
              <button className="btn btn-primary" onClick={this.handleReload}>
                Refresh Page
              </button>
            </div>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

export default ErrorBoundary;
