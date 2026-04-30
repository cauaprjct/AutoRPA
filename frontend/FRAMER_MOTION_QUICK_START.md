# Framer Motion Quick Start Guide

## 🚀 Quick Reference for AutoRPA Studio Animations

This guide provides quick copy-paste examples for common animation patterns.

---

## 📦 Import Statements

```tsx
// Import animated components
import {
  AnimatedCard,
  AnimatedButton,
  AnimatedModal,
  AnimatedModalFooter,
  PageTransition,
  StaggeredList,
} from '@/components/animated';

// Import animation variants (for custom animations)
import {
  fadeIn,
  slideIn,
  scaleUp,
  stagger,
  cardLift,
  buttonHover,
} from '@/lib/animations/variants';

// Import Framer Motion directly (for advanced usage)
import { motion, AnimatePresence } from 'framer-motion';
```

---

## 🎯 Common Patterns

### 1. Animated Card Grid (Dashboard Stats)

```tsx
import { AnimatedCardGrid, AnimatedCard } from '@/components/animated';

export function DashboardStats() {
  return (
    <AnimatedCardGrid columns={{ sm: 1, md: 2, lg: 3 }}>
      <AnimatedCard>
        <h3 className="text-sm font-medium text-muted-foreground">Total Workflows</h3>
        <p className="text-3xl font-bold mt-2">24</p>
      </AnimatedCard>
      <AnimatedCard>
        <h3 className="text-sm font-medium text-muted-foreground">Active Executions</h3>
        <p className="text-3xl font-bold mt-2">8</p>
      </AnimatedCard>
      <AnimatedCard>
        <h3 className="text-sm font-medium text-muted-foreground">Success Rate</h3>
        <p className="text-3xl font-bold mt-2">94%</p>
      </AnimatedCard>
    </AnimatedCardGrid>
  );
}
```

### 2. Button with Loading State

```tsx
import { AnimatedButton } from '@/components/animated';
import { useState } from 'react';

export function SubmitButton() {
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async () => {
    setIsLoading(true);
    try {
      await submitData();
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <AnimatedButton
      variant="primary"
      isLoading={isLoading}
      onClick={handleSubmit}
    >
      {isLoading ? 'Submitting...' : 'Submit'}
    </AnimatedButton>
  );
}
```

### 3. Confirmation Modal

```tsx
import { AnimatedModal, AnimatedModalFooter, AnimatedButton } from '@/components/animated';
import { useState } from 'react';

export function DeleteConfirmation({ onDelete }) {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <>
      <AnimatedButton variant="danger" onClick={() => setIsOpen(true)}>
        Delete
      </AnimatedButton>

      <AnimatedModal
        isOpen={isOpen}
        onClose={() => setIsOpen(false)}
        title="Delete Item"
        description="This action cannot be undone."
        size="sm"
      >
        <p className="text-sm text-muted-foreground">
          Are you sure you want to delete this item?
        </p>

        <AnimatedModalFooter>
          <AnimatedButton variant="ghost" onClick={() => setIsOpen(false)}>
            Cancel
          </AnimatedButton>
          <AnimatedButton variant="danger" onClick={onDelete}>
            Delete
          </AnimatedButton>
        </AnimatedModalFooter>
      </AnimatedModal>
    </>
  );
}
```

### 4. Page Transitions

```tsx
'use client';

import { usePathname } from 'next/navigation';
import { PageTransition } from '@/components/animated';

export default function Layout({ children }) {
  const pathname = usePathname();
  
  return (
    <PageTransition pageKey={pathname}>
      {children}
    </PageTransition>
  );
}
```

### 5. Staggered List (Workflows)

```tsx
import { StaggeredList } from '@/components/animated';
import { AnimatedCard } from '@/components/animated';

export function WorkflowList({ workflows }) {
  return (
    <StaggeredList staggerDelay={0.1}>
      {workflows.map((workflow) => (
        <AnimatedCard key={workflow.id} className="mb-4">
          <h3 className="font-semibold">{workflow.name}</h3>
          <p className="text-sm text-muted-foreground">{workflow.description}</p>
        </AnimatedCard>
      ))}
    </StaggeredList>
  );
}
```

### 6. Settings Drawer

```tsx
import { AnimatedDrawer, AnimatedButton } from '@/components/animated';
import { useState } from 'react';
import { Settings } from 'lucide-react';

export function SettingsPanel() {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <>
      <AnimatedButton variant="ghost" onClick={() => setIsOpen(true)}>
        <Settings className="h-5 w-5" />
      </AnimatedButton>

      <AnimatedDrawer
        isOpen={isOpen}
        onClose={() => setIsOpen(false)}
        side="right"
        title="Settings"
      >
        {/* Settings content */}
      </AnimatedDrawer>
    </>
  );
}
```

### 7. Custom Animation with Variants

```tsx
import { motion } from 'framer-motion';
import { fadeIn } from '@/lib/animations/variants';

export function CustomComponent() {
  return (
    <motion.div
      variants={fadeIn}
      initial="initial"
      animate="animate"
      exit="exit"
    >
      Content with fade-in animation
    </motion.div>
  );
}
```

### 8. Conditional Content with Fade

```tsx
import { FadeTransition } from '@/components/animated';

export function ConditionalContent({ show }) {
  return (
    <FadeTransition show={show}>
      <div>Content that fades in/out</div>
    </FadeTransition>
  );
}
```

### 9. Icon Button with Hover

```tsx
import { AnimatedIconButton } from '@/components/animated';
import { Heart } from 'lucide-react';

export function LikeButton({ onLike }) {
  return (
    <AnimatedIconButton size="md" onClick={onLike}>
      <Heart className="h-5 w-5" />
    </AnimatedIconButton>
  );
}
```

### 10. Form with Animated Buttons

```tsx
import { AnimatedButton } from '@/components/animated';

export function LoginForm() {
  return (
    <form className="space-y-4">
      <input type="email" placeholder="Email" className="w-full" />
      <input type="password" placeholder="Password" className="w-full" />
      
      <div className="flex gap-2">
        <AnimatedButton variant="ghost" type="button">
          Cancel
        </AnimatedButton>
        <AnimatedButton variant="primary" type="submit" className="flex-1">
          Login
        </AnimatedButton>
      </div>
    </form>
  );
}
```

---

## 🎨 Component Props Quick Reference

### AnimatedCard
```tsx
<AnimatedCard
  enableHover={true}      // Enable hover lift effect
  enableTap={true}        // Enable tap animation
  className="custom-class" // Additional CSS classes
>
  {children}
</AnimatedCard>
```

### AnimatedButton
```tsx
<AnimatedButton
  variant="primary"       // primary | secondary | outline | ghost | danger
  size="md"              // sm | md | lg
  isLoading={false}      // Show loading spinner
  enableHover={true}     // Enable hover animation
  enableTap={true}       // Enable tap animation
  disabled={false}       // Disable button
  onClick={handleClick}
>
  {children}
</AnimatedButton>
```

### AnimatedModal
```tsx
<AnimatedModal
  isOpen={isOpen}                    // Control visibility
  onClose={() => setIsOpen(false)}   // Close handler
  title="Modal Title"                // Optional title
  description="Description"          // Optional description
  size="md"                          // sm | md | lg | xl | full
  showCloseButton={true}             // Show X button
  closeOnBackdropClick={true}        // Close on backdrop click
  closeOnEscape={true}               // Close on Escape key
>
  {children}
</AnimatedModal>
```

### PageTransition
```tsx
<PageTransition
  pageKey={pathname}     // Unique key (usually pathname)
  className="custom"     // Additional CSS classes
>
  {children}
</PageTransition>
```

### StaggeredList
```tsx
<StaggeredList
  staggerDelay={0.1}     // Delay between items (seconds)
  className="container"  // Container CSS classes
  itemClassName="item"   // Item CSS classes
>
  {children}
</StaggeredList>
```

---

## 🎭 Animation Variants Reference

### Available Variants
- `fadeIn` - Fade in with vertical movement
- `slideIn.fromLeft` - Slide in from left
- `slideIn.fromRight` - Slide in from right
- `slideIn.fromTop` - Slide in from top
- `slideIn.fromBottom` - Slide in from bottom
- `scaleUp` - Scale up from smaller size
- `stagger.container` - Container for staggered children
- `stagger.item` - Item in staggered list
- `cardLift` - Hover lift effect
- `buttonHover` - Button hover effect
- `modal` - Modal appearance
- `backdrop` - Backdrop fade
- `pageTransition` - Page transition
- `spinner` - Loading spinner
- `pulse` - Pulse effect

### Custom Animation Example
```tsx
import { motion } from 'framer-motion';

const customVariant = {
  initial: { opacity: 0, scale: 0.8 },
  animate: { 
    opacity: 1, 
    scale: 1,
    transition: { duration: 0.3 }
  },
  exit: { opacity: 0, scale: 0.8 }
};

<motion.div
  variants={customVariant}
  initial="initial"
  animate="animate"
  exit="exit"
>
  Custom animated content
</motion.div>
```

---

## 🔧 Advanced Usage

### AnimatePresence for Conditional Rendering
```tsx
import { AnimatePresence, motion } from 'framer-motion';

export function ConditionalComponent({ show }) {
  return (
    <AnimatePresence mode="wait">
      {show && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
        >
          Content
        </motion.div>
      )}
    </AnimatePresence>
  );
}
```

### Layout Animations
```tsx
import { motion } from 'framer-motion';

<motion.div layout>
  Content that animates when layout changes
</motion.div>
```

### Gesture Animations
```tsx
import { motion } from 'framer-motion';

<motion.div
  whileHover={{ scale: 1.05 }}
  whileTap={{ scale: 0.95 }}
  drag
  dragConstraints={{ left: 0, right: 300 }}
>
  Draggable content
</motion.div>
```

---

## 📚 Resources

- **Full Documentation:** `frontend/src/components/animated/README.md`
- **Demo Page:** `/demo/animations`
- **Animation Variants:** `frontend/src/lib/animations/variants.ts`
- **Framer Motion Docs:** https://www.framer.com/motion/

---

## 💡 Best Practices

1. **Use AnimatePresence** for conditional rendering with exit animations
2. **Provide unique keys** when animating lists or conditional content
3. **Disable animations when needed** using `enableHover={false}` props
4. **Consider performance** - avoid animating too many elements simultaneously
5. **Use stagger** for lists to create smooth sequential animations
6. **Test with reduced motion** - Framer Motion respects user preferences automatically
7. **Keep animations subtle** - 200-400ms is usually enough
8. **Use hardware-accelerated properties** - transform and opacity are best

---

## 🐛 Troubleshooting

### Animation not working?
- Check if component is wrapped in `AnimatePresence` (for exit animations)
- Ensure unique `key` prop is provided
- Verify Framer Motion is imported correctly

### TypeScript errors?
- Import types from `framer-motion`: `import { Variants } from 'framer-motion'`
- Use `as const` for easing arrays: `ease: [0.25, 0.1, 0.25, 1] as const`

### Performance issues?
- Reduce number of simultaneously animated elements
- Use `will-change` CSS property sparingly
- Prefer transform/opacity over layout-affecting properties
- Use `layout` prop only when necessary

---

**Happy Animating! 🎉**
