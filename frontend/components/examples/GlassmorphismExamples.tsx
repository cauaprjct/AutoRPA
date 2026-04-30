/**
 * Glassmorphism Examples Component
 * 
 * This file demonstrates the usage of glassmorphism utilities
 * implemented in the AutoRPA Studio design system.
 * 
 * Requirements: 19.3, 19.5, 19.7, 19.10
 */

import React from 'react';

export function GlassmorphismExamples() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 via-secondary-50 to-accent-50 dark:from-gray-900 dark:via-gray-800 dark:to-gray-900 p-8">
      <div className="container mx-auto space-y-12">
        
        {/* Header */}
        <div className="text-center space-y-4 animate-fade-in-down">
          <h1 className="text-5xl font-bold text-gradient-primary">
            Glassmorphism Design System
          </h1>
          <p className="text-xl text-muted-foreground">
            Modern UI components with glass effects and smooth animations
          </p>
        </div>

        {/* Glass Cards Grid */}
        <section className="space-y-6">
          <h2 className="text-3xl font-heading text-gradient-accent">
            Glass Card Variations
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {/* Base Glass */}
            <div className="glass p-6 rounded-xl animate-fade-in-up" style={{ animationDelay: '0ms' }}>
              <h3 className="text-xl font-semibold mb-3">Base Glass</h3>
              <p className="text-muted-foreground">
                Subtle blur with 10% transparency. Perfect for overlays and floating elements.
              </p>
              <code className="block mt-4 p-2 bg-black/10 dark:bg-white/10 rounded font-mono text-sm">
                className="glass"
              </code>
            </div>

            {/* Glass Card */}
            <div className="glass-card p-6 rounded-xl animate-fade-in-up" style={{ animationDelay: '100ms' }}>
              <h3 className="text-xl font-semibold mb-3">Glass Card</h3>
              <p className="text-muted-foreground">
                Stronger blur with 30% transparency. Ideal for cards and containers with hover effects.
              </p>
              <code className="block mt-4 p-2 bg-black/10 dark:bg-white/10 rounded font-mono text-sm">
                className="glass-card"
              </code>
            </div>

            {/* Glass Panel */}
            <div className="glass-panel p-6 rounded-xl animate-fade-in-up" style={{ animationDelay: '200ms' }}>
              <h3 className="text-xl font-semibold mb-3">Glass Panel</h3>
              <p className="text-muted-foreground">
                Lighter effect with 20% transparency. Great for panels and sections.
              </p>
              <code className="block mt-4 p-2 bg-black/10 dark:bg-white/10 rounded font-mono text-sm">
                className="glass-panel"
              </code>
            </div>
          </div>
        </section>

        {/* Interactive Elements */}
        <section className="space-y-6">
          <h2 className="text-3xl font-heading text-gradient-accent">
            Interactive Glass Elements
          </h2>
          
          <div className="glass-card p-8 rounded-2xl space-y-6">
            {/* Glass Buttons */}
            <div className="space-y-4">
              <h3 className="text-xl font-semibold">Glass Buttons</h3>
              <div className="flex flex-wrap gap-4">
                <button className="glass-button px-6 py-3 rounded-lg font-medium">
                  Glass Button
                </button>
                <button className="glass-button px-6 py-3 rounded-lg font-medium glow-primary">
                  With Primary Glow
                </button>
                <button className="glass-button px-6 py-3 rounded-lg font-medium glow-accent">
                  With Accent Glow
                </button>
              </div>
            </div>

            {/* Glass Inputs */}
            <div className="space-y-4">
              <h3 className="text-xl font-semibold">Glass Inputs</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <input
                  type="text"
                  placeholder="Glass input with focus ring"
                  className="glass-input px-4 py-3 rounded-lg w-full focus-ring"
                />
                <input
                  type="email"
                  placeholder="Email with accent focus"
                  className="glass-input px-4 py-3 rounded-lg w-full focus-ring-accent"
                />
              </div>
            </div>
          </div>
        </section>

        {/* Animations Showcase */}
        <section className="space-y-6">
          <h2 className="text-3xl font-heading text-gradient-accent">
            Animation Examples
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
            <div className="glass-card p-6 rounded-xl animate-fade-in">
              <div className="w-12 h-12 bg-primary rounded-lg mb-4"></div>
              <h4 className="font-semibold mb-2">Fade In</h4>
              <code className="text-xs font-mono">animate-fade-in</code>
            </div>

            <div className="glass-card p-6 rounded-xl animate-slide-in-left">
              <div className="w-12 h-12 bg-secondary rounded-lg mb-4"></div>
              <h4 className="font-semibold mb-2">Slide Left</h4>
              <code className="text-xs font-mono">animate-slide-in-left</code>
            </div>

            <div className="glass-card p-6 rounded-xl animate-scale-in">
              <div className="w-12 h-12 bg-accent rounded-lg mb-4"></div>
              <h4 className="font-semibold mb-2">Scale In</h4>
              <code className="text-xs font-mono">animate-scale-in</code>
            </div>

            <div className="glass-card p-6 rounded-xl animate-bounce-in">
              <div className="w-12 h-12 gradient-primary rounded-lg mb-4"></div>
              <h4 className="font-semibold mb-2">Bounce In</h4>
              <code className="text-xs font-mono">animate-bounce-in</code>
            </div>
          </div>
        </section>

        {/* Elevation Levels */}
        <section className="space-y-6">
          <h2 className="text-3xl font-heading text-gradient-accent">
            Elevation Levels
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-5 gap-6">
            {[1, 2, 3, 4, 5].map((level) => (
              <div
                key={level}
                className={`glass-card p-6 rounded-xl elevation-${level} text-center`}
              >
                <div className="text-4xl font-bold text-gradient-primary mb-2">
                  {level}
                </div>
                <p className="text-sm text-muted-foreground">
                  Elevation {level}
                </p>
              </div>
            ))}
          </div>
        </section>

        {/* Gradient Examples */}
        <section className="space-y-6">
          <h2 className="text-3xl font-heading text-gradient-accent">
            Gradient Utilities
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Background Gradients */}
            <div className="space-y-4">
              <h3 className="text-xl font-semibold">Background Gradients</h3>
              <div className="gradient-primary p-6 rounded-xl text-white">
                <p className="font-semibold">Primary Gradient</p>
                <code className="text-xs opacity-80">gradient-primary</code>
              </div>
              <div className="gradient-secondary p-6 rounded-xl text-white">
                <p className="font-semibold">Secondary Gradient</p>
                <code className="text-xs opacity-80">gradient-secondary</code>
              </div>
              <div className="gradient-accent p-6 rounded-xl text-white">
                <p className="font-semibold">Accent Gradient</p>
                <code className="text-xs opacity-80">gradient-accent</code>
              </div>
              <div className="gradient-primary-to-accent p-6 rounded-xl text-white">
                <p className="font-semibold">Rainbow Gradient</p>
                <code className="text-xs opacity-80">gradient-primary-to-accent</code>
              </div>
            </div>

            {/* Text Gradients */}
            <div className="glass-card p-6 rounded-xl space-y-6">
              <h3 className="text-xl font-semibold">Text Gradients</h3>
              <div>
                <h4 className="text-4xl font-bold text-gradient-primary mb-2">
                  Primary Text
                </h4>
                <code className="text-xs font-mono">text-gradient-primary</code>
              </div>
              <div>
                <h4 className="text-4xl font-bold text-gradient-accent mb-2">
                  Accent Text
                </h4>
                <code className="text-xs font-mono">text-gradient-accent</code>
              </div>
              <div>
                <h4 className="text-4xl font-bold text-gradient-rainbow mb-2">
                  Rainbow Text
                </h4>
                <code className="text-xs font-mono">text-gradient-rainbow</code>
              </div>
            </div>
          </div>
        </section>

        {/* Responsive Example */}
        <section className="space-y-6">
          <h2 className="text-3xl font-heading text-gradient-accent">
            Responsive Design
          </h2>
          
          <div className="glass-card p-8 rounded-2xl">
            <div className="grid grid-cols-1 mobile:grid-cols-2 tablet:grid-cols-3 desktop:grid-cols-4 gap-4">
              <div className="glass-panel p-4 rounded-lg text-center">
                <p className="font-semibold">Mobile</p>
                <p className="text-sm text-muted-foreground">375px+</p>
              </div>
              <div className="glass-panel p-4 rounded-lg text-center">
                <p className="font-semibold">Tablet</p>
                <p className="text-sm text-muted-foreground">768px+</p>
              </div>
              <div className="glass-panel p-4 rounded-lg text-center">
                <p className="font-semibold">Desktop</p>
                <p className="text-sm text-muted-foreground">1920px+</p>
              </div>
              <div className="glass-panel p-4 rounded-lg text-center">
                <p className="font-semibold">Responsive</p>
                <p className="text-sm text-muted-foreground">All sizes</p>
              </div>
            </div>
          </div>
        </section>

        {/* Typography Example */}
        <section className="space-y-6">
          <h2 className="text-3xl font-heading text-gradient-accent">
            Typography System
          </h2>
          
          <div className="glass-card p-8 rounded-2xl space-y-6">
            <div>
              <h1 className="text-5xl font-heading mb-2">Heading 1</h1>
              <code className="text-sm font-mono text-muted-foreground">
                font-heading (Geist Sans)
              </code>
            </div>
            <div>
              <p className="text-lg font-sans mb-2">
                Body text using Geist Sans font family. This is the default font for all UI text.
              </p>
              <code className="text-sm font-mono text-muted-foreground">
                font-sans (Geist Sans)
              </code>
            </div>
            <div>
              <code className="block p-4 bg-black/10 dark:bg-white/10 rounded font-mono">
                const example = "Code using Geist Mono";
              </code>
              <code className="text-sm font-mono text-muted-foreground mt-2 block">
                font-mono (Geist Mono / JetBrains Mono)
              </code>
            </div>
          </div>
        </section>

        {/* Special Effects */}
        <section className="space-y-6">
          <h2 className="text-3xl font-heading text-gradient-accent">
            Special Effects
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="glass-card p-6 rounded-xl animate-shimmer">
              <h4 className="font-semibold mb-2">Shimmer Effect</h4>
              <p className="text-sm text-muted-foreground">
                Loading animation with shimmer
              </p>
            </div>

            <div className="glass-card p-6 rounded-xl animate-glow">
              <h4 className="font-semibold mb-2">Glow Effect</h4>
              <p className="text-sm text-muted-foreground">
                Pulsing glow animation
              </p>
            </div>

            <div className="glass-card p-6 rounded-xl animate-pulse-slow">
              <h4 className="font-semibold mb-2">Slow Pulse</h4>
              <p className="text-sm text-muted-foreground">
                Gentle pulsing effect
              </p>
            </div>
          </div>
        </section>

        {/* Footer */}
        <div className="glass-panel p-6 rounded-xl text-center animate-fade-in">
          <p className="text-muted-foreground">
            AutoRPA Studio Design System - Phase 1, Task 6.4
          </p>
          <p className="text-sm text-muted-foreground mt-2">
            Requirements: 19.3, 19.5, 19.7, 19.10
          </p>
        </div>
      </div>
    </div>
  );
}

export default GlassmorphismExamples;
