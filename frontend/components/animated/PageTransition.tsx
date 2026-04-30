'use client';

import React from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { pageTransition } from '@/lib/animations/variants';
import { cn } from '@/lib/utils';

interface PageTransitionProps {
  /**
   * Unique key for the page (usually the pathname)
   */
  pageKey: string;
  /**
   * Additional CSS classes
   */
  className?: string;
  /**
   * Page content
   */
  children: React.ReactNode;
}

/**
 * PageTransition Component
 * 
 * Wraps page content with smooth transition animations using AnimatePresence.
 * Use this component to wrap your page content for smooth transitions between routes.
 * 
 * @example
 * ```tsx
 * // In your layout or page component
 * 'use client';
 * 
 * import { usePathname } from 'next/navigation';
 * import { PageTransition } from '@/components/animated/PageTransition';
 * 
 * export default function Layout({ children }) {
 *   const pathname = usePathname();
 *   
 *   return (
 *     <PageTransition pageKey={pathname}>
 *       {children}
 *     </PageTransition>
 *   );
 * }
 * ```
 */
export function PageTransition({ pageKey, className, children }: PageTransitionProps) {
  return (
    <AnimatePresence mode="wait" initial={false}>
      <motion.div
        key={pageKey}
        variants={pageTransition}
        initial="initial"
        animate="animate"
        exit="exit"
        className={cn('w-full', className)}
      >
        {children}
      </motion.div>
    </AnimatePresence>
  );
}

/**
 * FadeTransition Component
 * 
 * Simple fade transition for content changes
 * 
 * @example
 * ```tsx
 * <FadeTransition show={isVisible}>
 *   <p>Content that fades in/out</p>
 * </FadeTransition>
 * ```
 */
interface FadeTransitionProps {
  /**
   * Whether content is visible
   */
  show: boolean;
  /**
   * Additional CSS classes
   */
  className?: string;
  /**
   * Content to animate
   */
  children: React.ReactNode;
}

export function FadeTransition({ show, className, children }: FadeTransitionProps) {
  return (
    <AnimatePresence mode="wait">
      {show && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: 0.2 }}
          className={className}
        >
          {children}
        </motion.div>
      )}
    </AnimatePresence>
  );
}

/**
 * SlideTransition Component
 * 
 * Slide transition for content changes
 * 
 * @example
 * ```tsx
 * <SlideTransition show={isVisible} direction="left">
 *   <p>Content that slides in/out</p>
 * </SlideTransition>
 * ```
 */
interface SlideTransitionProps {
  /**
   * Whether content is visible
   */
  show: boolean;
  /**
   * Direction to slide from
   * @default 'left'
   */
  direction?: 'left' | 'right' | 'top' | 'bottom';
  /**
   * Additional CSS classes
   */
  className?: string;
  /**
   * Content to animate
   */
  children: React.ReactNode;
}

export function SlideTransition({
  show,
  direction = 'left',
  className,
  children,
}: SlideTransitionProps) {
  const directionVariants = {
    left: { x: -100 },
    right: { x: 100 },
    top: { y: -100 },
    bottom: { y: 100 },
  };

  return (
    <AnimatePresence mode="wait">
      {show && (
        <motion.div
          initial={{ opacity: 0, ...directionVariants[direction] }}
          animate={{ opacity: 1, x: 0, y: 0 }}
          exit={{ opacity: 0, ...directionVariants[direction] }}
          transition={{ duration: 0.3, ease: [0.25, 0.1, 0.25, 1] }}
          className={className}
        >
          {children}
        </motion.div>
      )}
    </AnimatePresence>
  );
}

/**
 * StaggeredList Component
 * 
 * Animates list items with a stagger effect
 * 
 * @example
 * ```tsx
 * <StaggeredList>
 *   <div>Item 1</div>
 *   <div>Item 2</div>
 *   <div>Item 3</div>
 * </StaggeredList>
 * ```
 */
interface StaggeredListProps {
  /**
   * Additional CSS classes for container
   */
  className?: string;
  /**
   * Additional CSS classes for items
   */
  itemClassName?: string;
  /**
   * Delay between items in seconds
   * @default 0.1
   */
  staggerDelay?: number;
  /**
   * List items
   */
  children: React.ReactNode;
}

export function StaggeredList({
  className,
  itemClassName,
  staggerDelay = 0.1,
  children,
}: StaggeredListProps) {
  const containerVariants = {
    initial: {},
    animate: {
      transition: {
        staggerChildren: staggerDelay,
        delayChildren: 0.1,
      },
    },
  };

  const itemVariants = {
    initial: {
      opacity: 0,
      y: 20,
    },
    animate: {
      opacity: 1,
      y: 0,
      transition: {
        duration: 0.4,
        ease: [0.25, 0.1, 0.25, 1] as const,
      },
    },
  };

  return (
    <motion.div
      variants={containerVariants}
      initial="initial"
      animate="animate"
      className={className}
    >
      {React.Children.map(children, (child, index) => (
        <motion.div key={index} variants={itemVariants} className={itemClassName}>
          {child}
        </motion.div>
      ))}
    </motion.div>
  );
}
