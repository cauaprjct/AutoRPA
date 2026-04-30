'use client';

import React, { useEffect } from 'react';
import { motion, AnimatePresence, HTMLMotionProps } from 'framer-motion';
import { modal, backdrop } from '@/lib/animations/variants';
import { cn } from '@/lib/utils';
import { X } from 'lucide-react';
import { AnimatedIconButton } from './AnimatedButton';

interface AnimatedModalProps {
  /**
   * Whether the modal is open
   */
  isOpen: boolean;
  /**
   * Callback when modal should close
   */
  onClose: () => void;
  /**
   * Modal title
   */
  title?: string;
  /**
   * Modal description
   */
  description?: string;
  /**
   * Modal size
   * @default 'md'
   */
  size?: 'sm' | 'md' | 'lg' | 'xl' | 'full';
  /**
   * Whether to show close button
   * @default true
   */
  showCloseButton?: boolean;
  /**
   * Whether clicking backdrop closes modal
   * @default true
   */
  closeOnBackdropClick?: boolean;
  /**
   * Whether pressing Escape closes modal
   * @default true
   */
  closeOnEscape?: boolean;
  /**
   * Additional CSS classes for modal content
   */
  className?: string;
  /**
   * Modal content
   */
  children: React.ReactNode;
}

/**
 * AnimatedModal Component
 * 
 * A modal dialog with smooth animations using Framer Motion's AnimatePresence.
 * Includes backdrop, close button, and keyboard/click-outside handling.
 * 
 * @example
 * ```tsx
 * <AnimatedModal
 *   isOpen={isOpen}
 *   onClose={() => setIsOpen(false)}
 *   title="Modal Title"
 *   description="Modal description"
 * >
 *   <p>Modal content</p>
 * </AnimatedModal>
 * ```
 */
export function AnimatedModal({
  isOpen,
  onClose,
  title,
  description,
  size = 'md',
  showCloseButton = true,
  closeOnBackdropClick = true,
  closeOnEscape = true,
  className,
  children,
}: AnimatedModalProps) {
  // Handle escape key
  useEffect(() => {
    if (!closeOnEscape || !isOpen) return;

    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        onClose();
      }
    };

    document.addEventListener('keydown', handleEscape);
    return () => document.removeEventListener('keydown', handleEscape);
  }, [isOpen, onClose, closeOnEscape]);

  // Prevent body scroll when modal is open
  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = 'hidden';
    } else {
      document.body.style.overflow = 'unset';
    }

    return () => {
      document.body.style.overflow = 'unset';
    };
  }, [isOpen]);

  const sizeStyles = {
    sm: 'max-w-sm',
    md: 'max-w-md',
    lg: 'max-w-lg',
    xl: 'max-w-xl',
    full: 'max-w-full mx-4',
  };

  return (
    <AnimatePresence mode="wait">
      {isOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center">
          {/* Backdrop */}
          <motion.div
            variants={backdrop}
            initial="initial"
            animate="animate"
            exit="exit"
            className="absolute inset-0 bg-black/50 backdrop-blur-sm"
            onClick={closeOnBackdropClick ? onClose : undefined}
            aria-hidden="true"
          />

          {/* Modal Content */}
          <motion.div
            variants={modal}
            initial="initial"
            animate="animate"
            exit="exit"
            className={cn(
              'relative z-10 w-full',
              'glass-card rounded-lg shadow-xl',
              'max-h-[90vh] overflow-y-auto',
              sizeStyles[size],
              className
            )}
            role="dialog"
            aria-modal="true"
            aria-labelledby={title ? 'modal-title' : undefined}
            aria-describedby={description ? 'modal-description' : undefined}
          >
            {/* Header */}
            {(title || description || showCloseButton) && (
              <div className="flex items-start justify-between p-6 pb-4">
                <div className="flex-1">
                  {title && (
                    <h2
                      id="modal-title"
                      className="text-lg font-semibold leading-none tracking-tight"
                    >
                      {title}
                    </h2>
                  )}
                  {description && (
                    <p
                      id="modal-description"
                      className="text-sm text-muted-foreground mt-2"
                    >
                      {description}
                    </p>
                  )}
                </div>

                {showCloseButton && (
                  <AnimatedIconButton
                    size="sm"
                    onClick={onClose}
                    className="ml-4"
                    aria-label="Close modal"
                  >
                    <X className="h-4 w-4" />
                  </AnimatedIconButton>
                )}
              </div>
            )}

            {/* Body */}
            <div className="p-6 pt-0">{children}</div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  );
}

/**
 * AnimatedModalFooter Component
 * 
 * Footer section for modal with action buttons
 * 
 * @example
 * ```tsx
 * <AnimatedModalFooter>
 *   <AnimatedButton onClick={onCancel}>Cancel</AnimatedButton>
 *   <AnimatedButton variant="primary" onClick={onConfirm}>Confirm</AnimatedButton>
 * </AnimatedModalFooter>
 * ```
 */
interface AnimatedModalFooterProps {
  className?: string;
  children: React.ReactNode;
}

export function AnimatedModalFooter({ className, children }: AnimatedModalFooterProps) {
  return (
    <div
      className={cn(
        'flex items-center justify-end gap-2',
        'pt-4 mt-4 border-t border-border',
        className
      )}
    >
      {children}
    </div>
  );
}

/**
 * AnimatedDrawer Component
 * 
 * A drawer that slides in from the side
 * 
 * @example
 * ```tsx
 * <AnimatedDrawer
 *   isOpen={isOpen}
 *   onClose={() => setIsOpen(false)}
 *   side="right"
 * >
 *   <p>Drawer content</p>
 * </AnimatedDrawer>
 * ```
 */
interface AnimatedDrawerProps {
  isOpen: boolean;
  onClose: () => void;
  side?: 'left' | 'right';
  title?: string;
  showCloseButton?: boolean;
  closeOnBackdropClick?: boolean;
  closeOnEscape?: boolean;
  className?: string;
  children: React.ReactNode;
}

export function AnimatedDrawer({
  isOpen,
  onClose,
  side = 'right',
  title,
  showCloseButton = true,
  closeOnBackdropClick = true,
  closeOnEscape = true,
  className,
  children,
}: AnimatedDrawerProps) {
  // Handle escape key
  useEffect(() => {
    if (!closeOnEscape || !isOpen) return;

    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        onClose();
      }
    };

    document.addEventListener('keydown', handleEscape);
    return () => document.removeEventListener('keydown', handleEscape);
  }, [isOpen, onClose, closeOnEscape]);

  // Prevent body scroll when drawer is open
  useEffect(() => {
    if (isOpen) {
      document.body.style.overflow = 'hidden';
    } else {
      document.body.style.overflow = 'unset';
    }

    return () => {
      document.body.style.overflow = 'unset';
    };
  }, [isOpen]);

  const drawerVariants = {
    initial: {
      x: side === 'left' ? '-100%' : '100%',
    },
    animate: {
      x: 0,
      transition: {
        duration: 0.3,
        ease: [0.25, 0.1, 0.25, 1] as const,
      },
    },
    exit: {
      x: side === 'left' ? '-100%' : '100%',
      transition: {
        duration: 0.3,
        ease: [0.25, 0.1, 0.25, 1] as const,
      },
    },
  };

  return (
    <AnimatePresence mode="wait">
      {isOpen && (
        <div className="fixed inset-0 z-50">
          {/* Backdrop */}
          <motion.div
            variants={backdrop}
            initial="initial"
            animate="animate"
            exit="exit"
            className="absolute inset-0 bg-black/50 backdrop-blur-sm"
            onClick={closeOnBackdropClick ? onClose : undefined}
            aria-hidden="true"
          />

          {/* Drawer Content */}
          <motion.div
            variants={drawerVariants}
            initial="initial"
            animate="animate"
            exit="exit"
            className={cn(
              'fixed top-0 bottom-0 z-10',
              'w-full max-w-sm',
              'glass-panel shadow-xl',
              'overflow-y-auto',
              side === 'left' ? 'left-0' : 'right-0',
              className
            )}
            role="dialog"
            aria-modal="true"
            aria-labelledby={title ? 'drawer-title' : undefined}
          >
            {/* Header */}
            {(title || showCloseButton) && (
              <div className="flex items-center justify-between p-6 border-b border-border">
                {title && (
                  <h2
                    id="drawer-title"
                    className="text-lg font-semibold leading-none tracking-tight"
                  >
                    {title}
                  </h2>
                )}

                {showCloseButton && (
                  <AnimatedIconButton
                    size="sm"
                    onClick={onClose}
                    className={!title ? 'ml-auto' : ''}
                    aria-label="Close drawer"
                  >
                    <X className="h-4 w-4" />
                  </AnimatedIconButton>
                )}
              </div>
            )}

            {/* Body */}
            <div className="p-6">{children}</div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  );
}
