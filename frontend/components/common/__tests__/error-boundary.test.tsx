/**
 * Tests for the ErrorBoundary component.
 */

import { describe, it, expect, vi } from 'vitest';
import { render, screen, fireEvent } from '@testing-library/react';
import { ErrorBoundary, ErrorFallback } from '../error-boundary';

function ThrowError({ shouldThrow }: { shouldThrow: boolean }) {
  if (shouldThrow) {
    throw new Error('Boom!');
  }
  return <div>Healthy content</div>;
}

describe('ErrorBoundary', () => {
  it('renders children when no error occurs', () => {
    render(
      <ErrorBoundary>
        <div>Normal child</div>
      </ErrorBoundary>
    );
    expect(screen.getByText('Normal child')).toBeInTheDocument();
  });

  it('renders default fallback UI when child throws', () => {
    const consoleError = vi.spyOn(console, 'error').mockImplementation(() => {});

    render(
      <ErrorBoundary>
        <ThrowError shouldThrow />
      </ErrorBoundary>
    );

    expect(
      screen.getByText('Something went wrong. Please try again.')
    ).toBeInTheDocument();
    expect(screen.getByText('Boom!')).toBeInTheDocument();

    consoleError.mockRestore();
  });

  it('renders custom fallback when provided', () => {
    const consoleError = vi.spyOn(console, 'error').mockImplementation(() => {});

    render(
      <ErrorBoundary fallback={<div>Custom fallback</div>}>
        <ThrowError shouldThrow />
      </ErrorBoundary>
    );

    expect(screen.getByText('Custom fallback')).toBeInTheDocument();

    consoleError.mockRestore();
  });

  it('calls onError callback when child throws', () => {
    const consoleError = vi.spyOn(console, 'error').mockImplementation(() => {});
    const onError = vi.fn();

    render(
      <ErrorBoundary onError={onError}>
        <ThrowError shouldThrow />
      </ErrorBoundary>
    );

    expect(onError).toHaveBeenCalledTimes(1);
    expect(onError.mock.calls[0][0]).toBeInstanceOf(Error);

    consoleError.mockRestore();
  });
});

describe('ErrorFallback', () => {
  it('renders error message when provided', () => {
    const error = new Error('Something failed');
    render(<ErrorFallback error={error} />);

    expect(
      screen.getByText('Something went wrong. Please try again.')
    ).toBeInTheDocument();
    expect(screen.getByText('Something failed')).toBeInTheDocument();
  });

  it('renders retry button when onRetry is provided', () => {
    const onRetry = vi.fn();
    render(<ErrorFallback error={null} onRetry={onRetry} />);

    const button = screen.getByRole('button', { name: /try again/i });
    fireEvent.click(button);

    expect(onRetry).toHaveBeenCalledTimes(1);
  });

  it('does not render retry button when onRetry is not provided', () => {
    render(<ErrorFallback error={null} />);
    expect(screen.queryByRole('button')).not.toBeInTheDocument();
  });

  it('uses custom message when provided', () => {
    render(<ErrorFallback error={null} message="Custom message" />);
    expect(screen.getByText('Custom message')).toBeInTheDocument();
  });
});
