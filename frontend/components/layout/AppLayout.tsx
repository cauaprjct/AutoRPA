"use client";

import * as React from "react";
import { Sidebar } from "./Sidebar";
import { Header } from "./Header";
import { cn } from "@/lib/utils";
import { ErrorBoundary } from "@/components/common/error-boundary";

interface AppLayoutProps {
  children: React.ReactNode;
}

export function AppLayout({ children }: AppLayoutProps) {
  const [sidebarOpen, setSidebarOpen] = React.useState(true);

  return (
    <div className="min-h-screen bg-canvas text-text-primary">
      {/* Skip to main content link — WCAG 2.4.1 */}
      <a
        href="#main-content"
        className="sr-only focus:not-sr-only focus:fixed focus:top-2 focus:left-2 focus:z-[100] focus:px-4 focus:py-2 focus:bg-primary focus:text-primary-foreground focus:rounded-md focus:shadow-lg focus:outline-2 focus:outline-offset-2 focus:outline-primary"
      >
        Skip to main content
      </a>

      <Sidebar
        isOpen={sidebarOpen}
        onToggle={() => setSidebarOpen((s) => !s)}
      />

      <div
        className={cn(
          "min-h-screen flex flex-col transition-[padding] duration-150 ease-[cubic-bezier(0.4,0,0.2,1)]",
          sidebarOpen ? "lg:pl-[240px]" : "lg:pl-[56px]"
        )}
      >
        <Header onMenuClick={() => setSidebarOpen((s) => !s)} />

        <main
          id="main-content"
          tabIndex={-1}
          className="flex-1 px-4 md:px-6 lg:px-8 py-6 md:py-8 focus:outline-none"
        >
          <div className="mx-auto w-full max-w-screen-2xl">
            <ErrorBoundary>
              {children}
            </ErrorBoundary>
          </div>
        </main>
      </div>
    </div>
  );
}
