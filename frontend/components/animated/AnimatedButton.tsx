'use client';

import React from 'react';
import { motion, HTMLMotionProps } from 'framer-motion';
import { buttonHover } from '@/lib/animations/variants';
import { cn } from '@/lib/utils';

interface AnimatedButtonProps extends Omit<HTMLMotionProps<'button'>, 'variants'> {
  /**
   * Button variant style
   * @default 'primary'
   */
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost' | 'danger';
  /**
   * Button size
   * @default 'md'
   */
  size?: 'sm' | 'md' | 'lg';
  /**
   * Whether button is in loading state
   * @default false
   */
  isLoading?: boolean;
  /**
   * Whether to enable hover animation
   * @default true
   */
  enableHover?: boolean;
  /**
   * Whether to enable tap animation
   * @default true
   */
  enableTap?: boolean;
  /**
   * Additional CSS classes
   */
  className?: string;
  /**
   * Button content
   */
  children: React.ReactNode;
}

/**
 * AnimatedButton Component
 * 
 * A button component with built-in hover and tap micro-interactions.
 * Supports multiple variants and sizes with loading state.
 * 
 * @example
 * ```tsx
 * <AnimatedButton variant="primary" size="md" onClick={handleClick}>
 *   Click Me
 * </AnimatedButton>
 * ```
 */
export function AnimatedButton({
  variant = 'primary',
  size = 'md',
  isLoading = false,
  enableHover = true,
  enableTap = true,
  className,
  children,
  disabled,
  ...props
}: AnimatedButtonProps) {
  const variantStyles = {
    primary: 'bg-primary text-primary-foreground hover:bg-primary/90',
    secondary: 'bg-secondary text-secondary-foreground hover:bg-secondary/80',
    outline: 'border border-input bg-background hover:bg-accent hover:text-accent-foreground',
    ghost: 'hover:bg-accent hover:text-accent-foreground',
    danger: 'bg-destructive text-destructive-foreground hover:bg-destructive/90',
  };

  const sizeStyles = {
    sm: 'h-9 px-3 text-sm',
    md: 'h-10 px-4 py-2',
    lg: 'h-11 px-8 text-lg',
  };

  return (
    <motion.button
      variants={buttonHover}
      initial="initial"
      whileHover={enableHover && !disabled && !isLoading ? 'hover' : undefined}
      whileTap={enableTap && !disabled && !isLoading ? 'tap' : undefined}
      className={cn(
        'inline-flex items-center justify-center gap-2',
        'rounded-md font-medium',
        'transition-colors duration-200',
        'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2',
        'disabled:pointer-events-none disabled:opacity-50',
        variantStyles[variant],
        sizeStyles[size],
        className
      )}
      disabled={disabled || isLoading}
      {...props}
    >
      {isLoading && (
        <motion.div
          className="h-4 w-4 border-2 border-current border-t-transparent rounded-full"
          animate={{ rotate: 360 }}
          transition={{
            duration: 1,
            repeat: Infinity,
            ease: 'linear',
          }}
        />
      )}
      {children}
    </motion.button>
  );
}

/**
 * AnimatedIconButton Component
 * 
 * A circular icon button with animations
 * 
 * @example
 * ```tsx
 * <AnimatedIconButton>
 *   <Icon />
 * </AnimatedIconButton>
 * ```
 */
interface AnimatedIconButtonProps extends Omit<HTMLMotionProps<'button'>, 'variants'> {
  /**
   * Button size
   * @default 'md'
   */
  size?: 'sm' | 'md' | 'lg';
  /**
   * Whether to enable hover animation
   * @default true
   */
  enableHover?: boolean;
  /**
   * Whether to enable tap animation
   * @default true
   */
  enableTap?: boolean;
  className?: string;
  children: React.ReactNode;
}

export function AnimatedIconButton({
  size = 'md',
  enableHover = true,
  enableTap = true,
  className,
  children,
  disabled,
  ...props
}: AnimatedIconButtonProps) {
  const sizeStyles = {
    sm: 'h-8 w-8',
    md: 'h-10 w-10',
    lg: 'h-12 w-12',
  };

  return (
    <motion.button
      variants={buttonHover}
      initial="initial"
      whileHover={enableHover && !disabled ? 'hover' : undefined}
      whileTap={enableTap && !disabled ? 'tap' : undefined}
      className={cn(
        'inline-flex items-center justify-center',
        'rounded-full',
        'transition-colors duration-200',
        'hover:bg-accent hover:text-accent-foreground',
        'focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2',
        'disabled:pointer-events-none disabled:opacity-50',
        sizeStyles[size],
        className
      )}
      disabled={disabled}
      {...props}
    >
      {children}
    </motion.button>
  );
}
