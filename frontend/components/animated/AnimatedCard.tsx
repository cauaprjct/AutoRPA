'use client';

import React from 'react';
import { motion, HTMLMotionProps } from 'framer-motion';
import { cardLift } from '@/lib/animations/variants';
import { cn } from '@/lib/utils';

interface AnimatedCardProps extends Omit<HTMLMotionProps<'div'>, 'variants'> {
  /**
   * Whether to enable hover lift effect
   * @default true
   */
  enableHover?: boolean;
  /**
   * Whether to enable tap effect
   * @default true
   */
  enableTap?: boolean;
  /**
   * Additional CSS classes
   */
  className?: string;
  /**
   * Card content
   */
  children: React.ReactNode;
}

/**
 * AnimatedCard Component
 * 
 * A card component with built-in hover lift and tap animations.
 * Applies glassmorphism styling by default.
 * 
 * @example
 * ```tsx
 * <AnimatedCard>
 *   <h3>Card Title</h3>
 *   <p>Card content</p>
 * </AnimatedCard>
 * ```
 */
export function AnimatedCard({
  enableHover = true,
  enableTap = true,
  className,
  children,
  ...props
}: AnimatedCardProps) {
  return (
    <motion.div
      variants={cardLift}
      initial="initial"
      whileHover={enableHover ? 'hover' : undefined}
      whileTap={enableTap ? 'tap' : undefined}
      className={cn(
        'glass-card rounded-lg p-6',
        'transition-colors duration-200',
        className
      )}
      {...props}
    >
      {children}
    </motion.div>
  );
}

/**
 * AnimatedCardGrid Component
 * 
 * A grid container for animated cards with stagger effect
 * 
 * @example
 * ```tsx
 * <AnimatedCardGrid>
 *   <AnimatedCard>Card 1</AnimatedCard>
 *   <AnimatedCard>Card 2</AnimatedCard>
 * </AnimatedCardGrid>
 * ```
 */
interface AnimatedCardGridProps extends HTMLMotionProps<'div'> {
  /**
   * Number of columns (responsive)
   * @default { sm: 1, md: 2, lg: 3 }
   */
  columns?: {
    sm?: number;
    md?: number;
    lg?: number;
  };
  /**
   * Gap between cards
   * @default 6
   */
  gap?: number;
  className?: string;
  children: React.ReactNode;
}

export function AnimatedCardGrid({
  columns = { sm: 1, md: 2, lg: 3 },
  gap = 6,
  className,
  children,
  ...props
}: AnimatedCardGridProps) {
  // Use complete class names so Tailwind JIT can detect them
  const smCols = columns.sm || 1;
  const mdCols = columns.md || 2;
  const lgCols = columns.lg || 3;

  const gridColClasses = [
    smCols === 1 ? "grid-cols-1" : smCols === 2 ? "grid-cols-2" : smCols === 3 ? "grid-cols-3" : `grid-cols-${smCols}`,
    mdCols === 1 ? "md:grid-cols-1" : mdCols === 2 ? "md:grid-cols-2" : mdCols === 3 ? "md:grid-cols-3" : mdCols === 4 ? "md:grid-cols-4" : `md:grid-cols-${mdCols}`,
    lgCols === 1 ? "lg:grid-cols-1" : lgCols === 2 ? "lg:grid-cols-2" : lgCols === 3 ? "lg:grid-cols-3" : lgCols === 4 ? "lg:grid-cols-4" : `lg:grid-cols-${lgCols}`,
  ];

  const gapClasses = [
    "gap-0", "gap-1", "gap-2", "gap-3", "gap-4", "gap-5", "gap-6",
    "gap-8", "gap-10", "gap-12", "gap-16",
  ];
  const gapClass = gap >= 0 && gap < gapClasses.length ? gapClasses[gap] : `gap-${gap}`;

  return (
    <motion.div
      className={cn(
        "grid",
        gridColClasses[0],
        gridColClasses[1],
        gridColClasses[2],
        gapClass,
        className,
      )}
      {...props}
    >
      {children}
    </motion.div>
  );
}
