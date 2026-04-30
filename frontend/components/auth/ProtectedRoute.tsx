/**
 * ProtectedRoute Component
 * 
 * A wrapper component that protects routes from unauthenticated access.
 * Features:
 * - Redirects unauthenticated users to login with fade-out animation
 * - Implements role-based access control (RBAC)
 * - Shows animated loading state (skeleton + spinner) while checking auth
 * - Applies Framer Motion page transitions between routes
 * - Glassmorphism styling consistent with the app design
 * 
 * Requirements: 1.4, 1.5, 19.4, 19.8
 */

'use client';

import React, { useEffect } from 'react';
import { useRouter, usePathname } from 'next/navigation';
import { motion, AnimatePresence } from 'framer-motion';
import { useAuth } from '@/features/auth/hooks/useAuth';
import { UserRole } from '@/features/auth/types/auth.types';
import { fadeIn, pageTransition } from '@/lib/animations/variants';
import { Loader2 } from 'lucide-react';

interface ProtectedRouteProps {
  /**
   * Content to render when authenticated
   */
  children: React.ReactNode;
  /**
   * Required roles to access this route
   * If not specified, any authenticated user can access
   */
  requiredRoles?: UserRole[];
  /**
   * Custom redirect path for unauthenticated users
   * @default '/login'
   */
  redirectTo?: string;
  /**
   * Custom redirect path for unauthorized users (insufficient permissions)
   * @default '/unauthorized'
   */
  unauthorizedRedirectTo?: string;
}

/**
 * Loading Skeleton Component
 * Shows animated skeleton loaders while checking authentication
 */
function LoadingSkeleton() {
  return (
    <motion.div
      variants={fadeIn}
      initial="initial"
      animate="animate"
      exit="exit"
      className="min-h-screen flex items-center justify-center bg-gradient-to-br from-background via-background to-muted/20"
    >
      <div className="glass-card p-8 rounded-2xl max-w-md w-full mx-4">
        {/* Spinner */}
        <div className="flex justify-center mb-6">
          <motion.div
            animate={{ rotate: 360 }}
            transition={{
              duration: 1,
              repeat: Infinity,
              ease: 'linear',
            }}
          >
            <Loader2 className="w-12 h-12 text-primary" />
          </motion.div>
        </div>

        {/* Loading text */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.2 }}
          className="text-center mb-8"
        >
          <h2 className="text-xl font-semibold mb-2">Authenticating...</h2>
          <p className="text-muted-foreground text-sm">
            Please wait while we verify your credentials
          </p>
        </motion.div>

        {/* Skeleton loaders */}
        <div className="space-y-4">
          {[1, 2, 3].map((i) => (
            <motion.div
              key={i}
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.1 * i }}
              className="h-4 bg-muted/50 rounded-full animate-pulse"
              style={{
                width: `${100 - i * 15}%`,
              }}
            />
          ))}
        </div>

        {/* Progress bar */}
        <motion.div
          className="mt-6 h-1 bg-muted/30 rounded-full overflow-hidden"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ delay: 0.4 }}
        >
          <motion.div
            className="h-full bg-primary"
            initial={{ width: '0%' }}
            animate={{ width: '100%' }}
            transition={{
              duration: 2,
              ease: 'easeInOut',
              repeat: Infinity,
            }}
          />
        </motion.div>
      </div>
    </motion.div>
  );
}

/**
 * Unauthorized Access Component
 * Shows when user doesn't have required permissions
 */
function UnauthorizedAccess({ onGoBack }: { onGoBack: () => void }) {
  return (
    <motion.div
      variants={fadeIn}
      initial="initial"
      animate="animate"
      exit="exit"
      className="min-h-screen flex items-center justify-center bg-gradient-to-br from-background via-background to-muted/20"
    >
      <div className="glass-card p-8 rounded-2xl max-w-md w-full mx-4 text-center">
        {/* Icon */}
        <motion.div
          initial={{ scale: 0 }}
          animate={{ scale: 1 }}
          transition={{
            type: 'spring',
            stiffness: 200,
            damping: 15,
          }}
          className="w-20 h-20 mx-auto mb-6 rounded-full bg-destructive/10 flex items-center justify-center"
        >
          <svg
            className="w-10 h-10 text-destructive"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              strokeWidth={2}
              d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
            />
          </svg>
        </motion.div>

        {/* Message */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.2 }}
        >
          <h2 className="text-2xl font-bold mb-2">Access Denied</h2>
          <p className="text-muted-foreground mb-6">
            You don't have permission to access this page. Please contact your
            administrator if you believe this is an error.
          </p>

          <motion.button
            onClick={onGoBack}
            className="px-6 py-3 bg-primary text-primary-foreground rounded-lg font-medium hover:bg-primary/90 transition-colors"
            whileHover={{ scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
          >
            Go Back
          </motion.button>
        </motion.div>
      </div>
    </motion.div>
  );
}

/**
 * ProtectedRoute Component
 * 
 * Wraps content that requires authentication and/or specific roles.
 * Handles loading states, redirects, and animations.
 */
export function ProtectedRoute({
  children,
  requiredRoles,
  redirectTo = '/login',
  unauthorizedRedirectTo = '/unauthorized',
}: ProtectedRouteProps) {
  const { user, isAuthenticated, isLoading } = useAuth();
  const router = useRouter();
  const pathname = usePathname();

  // Check if user has required role
  const hasRequiredRole = React.useMemo(() => {
    if (!requiredRoles || requiredRoles.length === 0) {
      return true; // No specific role required
    }
    if (!user) {
      return false;
    }
    return requiredRoles.includes(user.role);
  }, [user, requiredRoles]);

  // Handle authentication and authorization
  useEffect(() => {
    if (isLoading) {
      return; // Still checking auth status
    }

    if (!isAuthenticated) {
      // Not authenticated - redirect to login with return URL
      const returnUrl = encodeURIComponent(pathname);
      router.push(`${redirectTo}?returnUrl=${returnUrl}`);
    }
  }, [isAuthenticated, isLoading, router, redirectTo, pathname]);

  // Show loading state while checking authentication
  if (isLoading) {
    return <LoadingSkeleton />;
  }

  // Not authenticated - show loading while redirecting
  if (!isAuthenticated) {
    return (
      <motion.div
        variants={fadeIn}
        initial="animate"
        exit="exit"
        className="min-h-screen flex items-center justify-center"
      >
        <LoadingSkeleton />
      </motion.div>
    );
  }

  // Authenticated but doesn't have required role
  if (!hasRequiredRole) {
    return (
      <UnauthorizedAccess
        onGoBack={() => router.back()}
      />
    );
  }

  // Authenticated and authorized - render children with page transition
  return (
    <AnimatePresence mode="wait">
      <motion.div
        key={pathname}
        variants={pageTransition}
        initial="initial"
        animate="animate"
        exit="exit"
        className="min-h-screen"
      >
        {children}
      </motion.div>
    </AnimatePresence>
  );
}

/**
 * Higher-order component version of ProtectedRoute
 * Useful for wrapping page components
 * 
 * @example
 * ```tsx
 * export default withProtectedRoute(DashboardPage, {
 *   requiredRoles: [UserRole.ADMIN, UserRole.DEVELOPER]
 * });
 * ```
 */
export function withProtectedRoute<P extends object>(
  Component: React.ComponentType<P>,
  options?: Omit<ProtectedRouteProps, 'children'>
) {
  return function ProtectedComponent(props: P) {
    return (
      <ProtectedRoute {...options}>
        <Component {...props} />
      </ProtectedRoute>
    );
  };
}
