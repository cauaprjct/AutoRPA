# Tailwind CSS Glassmorphism Guide - AutoRPA Studio

## Overview

This guide documents the custom Tailwind CSS configuration and glassmorphism utilities implemented for the AutoRPA Studio frontend. The configuration provides a complete design system with modern glassmorphism effects, smooth animations, and professional styling.

## Table of Contents

1. [Custom Colors](#custom-colors)
2. [Typography](#typography)
3. [Glassmorphism Utilities](#glassmorphism-utilities)
4. [Animations](#animations)
5. [Box Shadows](#box-shadows)
6. [Responsive Breakpoints](#responsive-breakpoints)
7. [Usage Examples](#usage-examples)

---

## Custom Colors

### Primary Colors (Professional Blue/Purple)
```tsx
// Usage examples
<div className="bg-primary-500 text-primary-foreground">Primary Button</div>
<div className="border-primary-300 hover:bg-primary-50">Primary Border</div>
```

Available shades: 50, 100, 200, 300, 400, 500 (default), 600, 700, 800, 900, 950

### Secondary Colors (Elegant Purple/Violet)
```tsx
<div className="bg-secondary-500 text-secondary-foreground">Secondary Button</div>
```

Available shades: 50, 100, 200, 300, 400, 500 (default), 600, 700, 800, 900, 950

### Accent Colors (Vibrant Cyan/Teal)
```tsx
<div className="bg-accent-500 text-accent-foreground">Accent Button</div>
```

Available shades: 50, 100, 200, 300, 400, 500 (default), 600, 700, 800, 900, 950

### Dark Mode Support
All colors automatically adjust for dark mode using the `.dark` class:
```tsx
<div className="bg-white dark:bg-black/90">
  Content adapts to theme
</div>
```

---

## Typography

### Font Families

**Sans-serif (UI Text):**
- Primary: Geist Sans
- Fallback: Inter, system-ui, sans-serif

**Monospace (Code):**
- Primary: Geist Mono
- Fallback: JetBrains Mono, Consolas, monospace

### Usage
```tsx
<p className="font-sans">Regular UI text</p>
<code className="font-mono">Code snippet</code>
<h1 className="font-heading">Heading text</h1>
```

---

## Glassmorphism Utilities

### Base Glass Effect
Subtle blur with transparency - perfect for overlays and floating elements.

```tsx
<div className="glass p-4 rounded-lg">
  Base glass effect with subtle blur
</div>
```

**CSS Properties:**
- `backdrop-blur-md` (8px blur)
- `bg-white/10` (10% white in light mode)
- `bg-black/10` (10% black in dark mode)
- Border with 20% white opacity

### Glass Card
More prominent effect with stronger blur - ideal for cards and containers.

```tsx
<div className="glass-card p-6 rounded-xl">
  <h3>Card Title</h3>
  <p>Card content with glass effect</p>
</div>
```

**Features:**
- Stronger backdrop blur (12px)
- 30% background opacity
- Hover effect (increases to 40% opacity)
- Smooth transition (300ms)
- Glass shadow for depth

### Glass Panel
Lighter effect for panels and sections.

```tsx
<div className="glass-panel p-4 rounded-lg">
  Panel content with light glass effect
</div>
```

**CSS Properties:**
- `backdrop-blur-sm` (4px blur)
- 20% background opacity
- Subtle border and shadow

### Glass Modal
Strong blur for modals and overlays.

```tsx
<div className="glass-modal p-8 rounded-2xl">
  <h2>Modal Title</h2>
  <p>Modal content</p>
</div>
```

**Features:**
- Extra strong blur (16px)
- 40% background opacity
- Prominent border and shadow

### Glass Navbar
Optimized for navigation bars with sticky positioning.

```tsx
<nav className="glass-navbar px-6 py-4">
  <div className="flex items-center justify-between">
    <Logo />
    <Navigation />
  </div>
</nav>
```

**Features:**
- Sticky positioning (`sticky top-0 z-50`)
- 80% background opacity for better readability
- Bottom border
- Optimized for navigation

### Glass Sidebar
Optimized for sidebars with right border.

```tsx
<aside className="glass-sidebar p-4 h-screen">
  <SidebarContent />
</aside>
```

**Features:**
- 90% background opacity
- Right border
- Strong blur for separation

### Glass Button
Interactive glass effect for buttons.

```tsx
<button className="glass-button px-4 py-2 rounded-lg">
  Click me
</button>
```

**Features:**
- Hover effect (increases opacity)
- Active scale effect (0.95)
- Smooth transitions

### Glass Input
Form inputs with glass effect.

```tsx
<input 
  type="text" 
  className="glass-input px-4 py-2 rounded-lg w-full"
  placeholder="Enter text..."
/>
```

**Features:**
- Focus effect (increases opacity)
- Primary color ring on focus
- Smooth transitions

---

## Animations

### Fade Animations

```tsx
// Fade in
<div className="animate-fade-in">Content fades in</div>

// Fade out
<div className="animate-fade-out">Content fades out</div>

// Fade in from bottom
<div className="animate-fade-in-up">Content slides up while fading</div>

// Fade in from top
<div className="animate-fade-in-down">Content slides down while fading</div>
```

### Slide Animations

```tsx
// Slide in (from top)
<div className="animate-slide-in">Slides in from top</div>

// Slide in from left
<div className="animate-slide-in-left">Slides in from left</div>

// Slide in from right
<div className="animate-slide-in-right">Slides in from right</div>

// Slide out
<div className="animate-slide-out">Slides out to top</div>
```

### Scale Animations

```tsx
// Scale up
<div className="animate-scale-up">Scales up from 95%</div>

// Scale down
<div className="animate-scale-down">Scales down to 95%</div>

// Scale in (smooth)
<div className="animate-scale-in">Scales in from 90%</div>
```

### Special Animations

```tsx
// Bounce in
<div className="animate-bounce-in">Bounces in with spring effect</div>

// Spring
<div className="animate-spring">Spring animation</div>

// Shimmer effect
<div className="animate-shimmer">Shimmer loading effect</div>

// Glow effect
<div className="animate-glow">Pulsing glow effect</div>
```

### Pulse and Spin Variations

```tsx
// Slow pulse
<div className="animate-pulse-slow">Slow pulsing</div>

// Fast pulse
<div className="animate-pulse-fast">Fast pulsing</div>

// Slow spin
<div className="animate-spin-slow">Slow spinning</div>

// Fast spin
<div className="animate-spin-fast">Fast spinning</div>
```

---

## Box Shadows

### Glass Shadows
Subtle shadows optimized for glassmorphism:

```tsx
<div className="shadow-glass-sm">Small glass shadow</div>
<div className="shadow-glass-md">Medium glass shadow</div>
<div className="shadow-glass-lg">Large glass shadow</div>
<div className="shadow-glass-xl">Extra large glass shadow</div>
```

### Elevation Shadows
Material Design-inspired elevation:

```tsx
<div className="elevation-1">Elevation level 1</div>
<div className="elevation-2">Elevation level 2</div>
<div className="elevation-3">Elevation level 3</div>
<div className="elevation-4">Elevation level 4</div>
<div className="elevation-5">Elevation level 5</div>
```

### Colored Shadows (Glow Effects)

```tsx
// Primary glow
<button className="glow-primary">Primary glow button</button>

// Accent glow
<button className="glow-accent">Accent glow button</button>
```

### Inner Shadows

```tsx
<div className="shadow-inner-sm">Small inner shadow</div>
<div className="shadow-inner-md">Medium inner shadow</div>
```

---

## Responsive Breakpoints

### Standard Breakpoints
```tsx
// Mobile first approach
<div className="text-sm md:text-base lg:text-lg xl:text-xl">
  Responsive text size
</div>
```

Available breakpoints:
- `xs`: 375px (Mobile)
- `sm`: 640px (Small tablets)
- `md`: 768px (Tablets)
- `lg`: 1024px (Small desktops)
- `xl`: 1280px (Desktops)
- `2xl`: 1536px (Large desktops)
- `3xl`: 1920px (Full HD and above)

### Explicit Breakpoints
```tsx
// Using explicit names
<div className="mobile:text-sm tablet:text-base desktop:text-lg">
  Explicit responsive text
</div>
```

- `mobile`: 375px
- `tablet`: 768px
- `desktop`: 1920px

---

## Usage Examples

### Complete Glass Card Component

```tsx
export function GlassCard({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="glass-card p-6 rounded-xl animate-fade-in-up hover:elevation-3 transition-smooth">
      <h3 className="text-xl font-heading text-gradient-primary mb-4">
        {title}
      </h3>
      <div className="text-foreground/80">
        {children}
      </div>
    </div>
  );
}
```

### Glass Modal with Animation

```tsx
export function GlassModal({ isOpen, onClose, children }: ModalProps) {
  if (!isOpen) return null;
  
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      {/* Backdrop */}
      <div 
        className="absolute inset-0 bg-black/50 backdrop-blur-sm animate-fade-in"
        onClick={onClose}
      />
      
      {/* Modal */}
      <div className="glass-modal p-8 rounded-2xl max-w-lg w-full relative z-10 animate-scale-in">
        {children}
      </div>
    </div>
  );
}
```

### Glass Navigation Bar

```tsx
export function Navbar() {
  return (
    <nav className="glass-navbar">
      <div className="container mx-auto px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-8">
            <Logo className="text-gradient-primary" />
            <NavLinks />
          </div>
          
          <div className="flex items-center space-x-4">
            <ThemeToggle />
            <button className="glass-button px-4 py-2 rounded-lg">
              Sign In
            </button>
          </div>
        </div>
      </div>
    </nav>
  );
}
```

### Glass Form with Inputs

```tsx
export function LoginForm() {
  return (
    <form className="glass-card p-8 rounded-2xl max-w-md mx-auto space-y-6 animate-fade-in-up">
      <h2 className="text-2xl font-heading text-gradient-primary">
        Welcome Back
      </h2>
      
      <div className="space-y-4">
        <input
          type="email"
          placeholder="Email"
          className="glass-input px-4 py-3 rounded-lg w-full focus-ring"
        />
        
        <input
          type="password"
          placeholder="Password"
          className="glass-input px-4 py-3 rounded-lg w-full focus-ring"
        />
      </div>
      
      <button 
        type="submit"
        className="w-full gradient-primary text-white px-6 py-3 rounded-lg font-medium hover:elevation-2 transition-smooth"
      >
        Sign In
      </button>
    </form>
  );
}
```

### Dashboard with Glass Panels

```tsx
export function Dashboard() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 via-secondary-50 to-accent-50 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900">
      <div className="container mx-auto p-6 space-y-6">
        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {stats.map((stat, index) => (
            <div 
              key={stat.id}
              className="glass-panel p-6 rounded-xl animate-fade-in-up hover:glass-card transition-smooth"
              style={{ animationDelay: `${index * 100}ms` }}
            >
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-muted-foreground">{stat.label}</p>
                  <p className="text-3xl font-bold text-gradient-primary mt-2">
                    {stat.value}
                  </p>
                </div>
                <div className="p-3 rounded-lg bg-primary/10">
                  <stat.icon className="w-6 h-6 text-primary" />
                </div>
              </div>
            </div>
          ))}
        </div>
        
        {/* Main Content */}
        <div className="glass-card p-8 rounded-2xl">
          <h2 className="text-2xl font-heading mb-6">Recent Activity</h2>
          <ActivityList />
        </div>
      </div>
    </div>
  );
}
```

---

## Transition Utilities

### Smooth Transitions

```tsx
// Smooth transition (300ms)
<div className="transition-smooth hover:scale-105">
  Smooth hover effect
</div>

// Spring transition (400ms with spring easing)
<div className="transition-spring hover:scale-105">
  Spring hover effect
</div>

// Bounce transition (350ms with bounce easing)
<div className="transition-bounce hover:scale-105">
  Bounce hover effect
</div>
```

---

## Gradient Utilities

### Background Gradients

```tsx
// Primary gradient
<div className="gradient-primary p-6 rounded-lg text-white">
  Primary gradient background
</div>

// Secondary gradient
<div className="gradient-secondary p-6 rounded-lg text-white">
  Secondary gradient background
</div>

// Accent gradient
<div className="gradient-accent p-6 rounded-lg text-white">
  Accent gradient background
</div>

// Multi-color gradient
<div className="gradient-primary-to-accent p-6 rounded-lg text-white">
  Rainbow gradient background
</div>
```

### Text Gradients

```tsx
// Primary text gradient
<h1 className="text-4xl font-bold text-gradient-primary">
  Gradient Text
</h1>

// Accent text gradient
<h2 className="text-3xl font-bold text-gradient-accent">
  Accent Gradient
</h2>

// Rainbow text gradient
<h3 className="text-2xl font-bold text-gradient-rainbow">
  Rainbow Gradient
</h3>
```

---

## Additional Utilities

### Scrollbar Styling

```tsx
<div className="scrollbar-thin h-96 overflow-y-auto">
  <LongContent />
</div>
```

### Focus Ring

```tsx
// Primary focus ring
<button className="focus-ring px-4 py-2 rounded-lg">
  Button with focus ring
</button>

// Accent focus ring
<button className="focus-ring-accent px-4 py-2 rounded-lg">
  Button with accent focus ring
</button>
```

---

## Best Practices

### 1. Layering Glass Effects
```tsx
// Good: Layer glass effects for depth
<div className="glass-panel p-8">
  <div className="glass-card p-6">
    Nested glass effects create depth
  </div>
</div>
```

### 2. Combining with Animations
```tsx
// Good: Combine glass with animations
<div className="glass-card animate-fade-in-up hover:elevation-3 transition-smooth">
  Animated glass card
</div>
```

### 3. Responsive Glass Effects
```tsx
// Good: Adjust glass effects for mobile
<div className="glass-panel md:glass-card p-4 md:p-6">
  Lighter effect on mobile, stronger on desktop
</div>
```

### 4. Dark Mode Considerations
```tsx
// Good: Test in both light and dark modes
<div className="glass-card bg-white/30 dark:bg-black/30">
  Works well in both themes
</div>
```

### 5. Performance
- Use `backdrop-blur` sparingly on mobile devices
- Prefer `glass-panel` over `glass-card` for large areas
- Combine with `will-change` for animated elements

---

## Requirements Fulfilled

This implementation fulfills the following requirements from the spec:

- ✅ **Requirement 19.3**: Tailwind CSS for styling
- ✅ **Requirement 19.5**: Glassmorphism effects in cards and modals
- ✅ **Requirement 19.7**: Typography with Inter/Geist and JetBrains Mono
- ✅ **Requirement 19.10**: Consistent color palette with CSS variables

---

## Additional Resources

- [Tailwind CSS Documentation](https://tailwindcss.com/docs)
- [Glassmorphism Design Trend](https://uxdesign.cc/glassmorphism-in-user-interfaces-1f39bb1308c9)
- [OKLCH Color Space](https://oklch.com/)

---

**Last Updated:** Phase 1 - Task 6.4 Completion
**Version:** 1.0.0
