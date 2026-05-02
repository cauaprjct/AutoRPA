"use client";

/**
 * Sidebar — Linear-inspired (see design-system/DESIGN.md)
 *
 * - Width 240px expanded / 56px collapsed
 * - bg: surface, border-right: subtle
 * - Items: 28px height, 6px radius, gap 8px
 * - Active: brand-soft bg + brand text + 2px left accent bar
 */

import * as React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Workflow as WorkflowIcon,
  PlayCircle,
  FileText,
  Settings,
  Bot,
  PanelLeftClose,
  PanelLeftOpen,
  Sparkles,
  BarChart3,
  Calendar,
  MessageCircle,
} from "lucide-react";
import { cn } from "@/lib/utils";

interface SidebarProps {
  isOpen: boolean;
  onToggle: () => void;
}

interface NavItem {
  name: string;
  href: string;
  icon: React.ComponentType<{ className?: string; strokeWidth?: number }>;
  shortcut?: string;
}

interface NavSection {
  label?: string;
  items: NavItem[];
}

const SECTIONS: NavSection[] = [
  {
    items: [
      { name: "Dashboard", href: "/dashboard", icon: LayoutDashboard, shortcut: "G D" },
      { name: "Workflows", href: "/workflows", icon: WorkflowIcon, shortcut: "G W" },
      { name: "Executions", href: "/executions", icon: PlayCircle, shortcut: "G E" },
      { name: "Analytics", href: "/analytics", icon: BarChart3, shortcut: "G A" },
    ],
  },
  {
    label: "Resources",
    items: [
      { name: "Documents", href: "/documents", icon: FileText },
      { name: "Scheduling", href: "/scheduling", icon: Calendar },
      { name: "AI Agent", href: "/ai-agent", icon: Bot },
    ],
  },
  {
    label: "Integrations",
    items: [
      { name: "WhatsApp", href: "/integrations/whatsapp", icon: MessageCircle },
    ],
  },
  {
    label: "Account",
    items: [{ name: "Settings", href: "/settings", icon: Settings }],
  },
];

export function Sidebar({ isOpen, onToggle }: SidebarProps) {
  const pathname = usePathname();

  return (
    <>
      {/* Mobile backdrop */}
      {isOpen && (
        <div
          className="fixed inset-0 z-40 glass-overlay lg:hidden"
          onClick={onToggle}
          aria-hidden
        />
      )}

      <aside
        className={cn(
          "fixed left-0 top-0 z-50 h-screen flex flex-col",
          "bg-surface border-r border-border-subtle",
          "transition-[width,transform] duration-150 ease-[cubic-bezier(0.4,0,0.2,1)]",
          isOpen ? "w-[240px]" : "w-[56px]",
          isOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"
        )}
      >
        {/* Brand row */}
        <div
          className={cn(
            "flex h-12 items-center border-b border-border-subtle",
            isOpen ? "px-3" : "px-2 justify-center"
          )}
        >
          <Link
            href="/dashboard"
            className={cn(
              "flex items-center gap-2 group flex-1 min-w-0",
              !isOpen && "justify-center"
            )}
          >
            <div className="flex h-6 w-6 items-center justify-center rounded-md bg-brand text-white shrink-0">
              <Sparkles className="h-3.5 w-3.5" strokeWidth={2.25} />
            </div>
            {isOpen && (
              <span className="text-body-sm font-semibold text-text-primary tracking-tight">
                AutoRPA
              </span>
            )}
          </Link>

          {isOpen && (
            <button
              type="button"
              onClick={onToggle}
              className={cn(
                "h-6 w-6 hidden lg:flex items-center justify-center rounded text-text-tertiary",
                "hover:bg-white/[0.04] hover:text-text-primary",
                "transition-colors duration-150"
              )}
              aria-label="Collapse sidebar"
            >
              <PanelLeftClose className="h-3.5 w-3.5" strokeWidth={2} />
            </button>
          )}
        </div>

        {/* Nav */}
        <nav className="flex-1 overflow-y-auto scrollbar-thin px-2 py-3 space-y-4">
          {SECTIONS.map((section, idx) => (
            <div key={idx}>
              {isOpen && section.label && (
                <div className="text-caption text-text-tertiary px-2 mb-1.5">
                  {section.label}
                </div>
              )}
              <div className="space-y-px">
                {section.items.map((item) => {
                  const active =
                    pathname === item.href ||
                    pathname?.startsWith(item.href + "/");
                  const Icon = item.icon;

                  return (
                    <Link
                      key={item.href}
                      href={item.href}
                      className={cn(
                        "group relative flex items-center gap-2 h-7 rounded-md",
                        "transition-colors duration-120 ease-[cubic-bezier(0.4,0,0.2,1)]",
                        isOpen ? "px-2" : "justify-center px-0",
                        active
                          ? "bg-brand-soft text-brand"
                          : "text-text-secondary hover:bg-white/[0.04] hover:text-text-primary"
                      )}
                      aria-current={active ? "page" : undefined}
                    >
                      {/* Left accent bar (active) */}
                      {active && (
                        <span
                          className="absolute left-0 top-1/2 -translate-y-1/2 h-4 w-[2px] rounded-[1px] bg-brand"
                          aria-hidden
                        />
                      )}

                      <Icon
                        className={cn(
                          "h-4 w-4 shrink-0",
                          active ? "text-brand" : "text-text-tertiary group-hover:text-text-primary"
                        )}
                        strokeWidth={2}
                      />

                      {isOpen && (
                        <>
                          <span className="text-[13px] font-medium tracking-[-0.005em] truncate">
                            {item.name}
                          </span>
                          {item.shortcut && (
                            <span className="ml-auto text-mono text-text-tertiary opacity-0 group-hover:opacity-100 transition-opacity">
                              {item.shortcut}
                            </span>
                          )}
                        </>
                      )}

                      {/* Tooltip for collapsed */}
                      {!isOpen && (
                        <span
                          className={cn(
                            "pointer-events-none absolute left-full ml-2 hidden lg:group-hover:block",
                            "bg-elevated border border-border-default rounded-md shadow-pop",
                            "px-2 py-1 text-[12px] font-medium text-text-primary whitespace-nowrap",
                            "animate-in-fast"
                          )}
                        >
                          {item.name}
                        </span>
                      )}
                    </Link>
                  );
                })}
              </div>
            </div>
          ))}
        </nav>

        {/* Footer */}
        <div
          className={cn(
            "border-t border-border-subtle px-3 py-2.5 flex items-center gap-2",
            !isOpen && "justify-center px-2"
          )}
        >
          <span className="relative flex h-1.5 w-1.5 shrink-0">
            <span className="absolute inline-flex h-full w-full rounded-full bg-success opacity-60 animate-ping" />
            <span className="relative inline-flex h-1.5 w-1.5 rounded-full bg-success" />
          </span>
          {isOpen && (
            <span className="text-[12px] text-text-tertiary tracking-[-0.005em]">
              All systems normal
            </span>
          )}
          {!isOpen && (
            <button
              type="button"
              onClick={onToggle}
              className={cn(
                "hidden lg:flex h-6 w-6 items-center justify-center rounded text-text-tertiary",
                "hover:bg-white/[0.04] hover:text-text-primary transition-colors duration-150"
              )}
              aria-label="Expand sidebar"
            >
              <PanelLeftOpen className="h-3.5 w-3.5" strokeWidth={2} />
            </button>
          )}
        </div>
      </aside>
    </>
  );
}
