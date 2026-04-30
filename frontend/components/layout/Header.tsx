"use client";

/**
 * Header — Linear-inspired (see design-system/DESIGN.md)
 *
 * - Height 48px, sticky, glass-blurred
 * - Search 360px with ⌘K hint
 * - Subtle border-bottom
 */

import * as React from "react";
import { useRouter } from "next/navigation";
import {
  Menu,
  Bell,
  Search,
  User as UserIcon,
  LogOut,
  Settings as SettingsIcon,
  Plus,
} from "lucide-react";
import { useAuth } from "@/features/auth/hooks/useAuth";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { cn } from "@/lib/utils";

interface HeaderProps {
  onMenuClick: () => void;
}

function Kbd({ children }: { children: React.ReactNode }) {
  return (
    <kbd
      className={cn(
        "inline-flex items-center justify-center min-w-[18px] h-[18px] px-1",
        "rounded-[4px] border border-border-default bg-elevated",
        "text-[10px] font-medium text-text-tertiary leading-none"
      )}
    >
      {children}
    </kbd>
  );
}

export function Header({ onMenuClick }: HeaderProps) {
  const router = useRouter();
  const { user, logout } = useAuth();
  const [notificationCount] = React.useState(3);

  const initials = React.useMemo(() => {
    const name = user?.full_name?.trim() || user?.email || "?";
    return name
      .split(/\s+/)
      .slice(0, 2)
      .map((n) => n.charAt(0).toUpperCase())
      .join("");
  }, [user]);

  return (
    <header
      className={cn(
        "sticky top-0 z-30 h-12 glass-header border-b border-border-subtle"
      )}
    >
      <div className="h-full flex items-center gap-2 px-4 md:px-6">
        {/* Mobile menu */}
        <button
          type="button"
          onClick={onMenuClick}
          className={cn(
            "lg:hidden h-8 w-8 flex items-center justify-center rounded-md",
            "text-text-secondary hover:text-text-primary hover:bg-white/[0.04]",
            "transition-colors duration-150"
          )}
          aria-label="Toggle menu"
        >
          <Menu className="h-4 w-4" strokeWidth={2} />
        </button>

        {/* Search (desktop) */}
        <div className="hidden md:flex items-center relative w-[360px] max-w-[40vw]">
          <Search
            className="absolute left-2.5 h-3.5 w-3.5 text-text-tertiary pointer-events-none"
            strokeWidth={2}
          />
          <input
            type="search"
            placeholder="Search workflows, executions…"
            className={cn(
              "w-full h-8 pl-8 pr-14 rounded-md",
              "bg-input-bg border border-border-default",
              "text-[13px] text-text-primary placeholder:text-text-tertiary",
              "outline-none transition-colors duration-150",
              "hover:border-border-strong",
              "focus:border-brand focus:ring-[3px] focus:ring-brand-glow"
            )}
          />
          <div className="absolute right-2 flex items-center gap-1">
            <Kbd>⌘</Kbd>
            <Kbd>K</Kbd>
          </div>
        </div>

        <div className="flex-1" />

        {/* Right cluster */}
        <div className="flex items-center gap-1">
          {/* New workflow CTA — primary action of the app */}
          <button
            type="button"
            onClick={() => router.push("/workflows/builder")}
            className={cn(
              "hidden sm:inline-flex items-center gap-1.5 h-8 px-3 rounded-md",
              "bg-brand text-white text-[13px] font-medium tracking-[-0.005em]",
              "hover:bg-brand-hover active:bg-brand-pressed",
              "transition-colors duration-150"
            )}
          >
            <Plus className="h-3.5 w-3.5" strokeWidth={2.25} />
            <span>New workflow</span>
          </button>

          {/* Mobile search */}
          <button
            type="button"
            className={cn(
              "md:hidden h-8 w-8 flex items-center justify-center rounded-md",
              "text-text-secondary hover:text-text-primary hover:bg-white/[0.04]"
            )}
            aria-label="Search"
          >
            <Search className="h-4 w-4" strokeWidth={2} />
          </button>

          {/* Notifications */}
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <button
                type="button"
                className={cn(
                  "relative h-8 w-8 flex items-center justify-center rounded-md",
                  "text-text-secondary hover:text-text-primary hover:bg-white/[0.04]",
                  "transition-colors duration-150"
                )}
                aria-label="Notifications"
              >
                <Bell className="h-4 w-4" strokeWidth={2} />
                {notificationCount > 0 && (
                  <span
                    className={cn(
                      "absolute top-1 right-1 h-1.5 w-1.5 rounded-full bg-danger",
                      "ring-2 ring-canvas"
                    )}
                  />
                )}
              </button>
            </DropdownMenuTrigger>
            <DropdownMenuContent
              align="end"
              className={cn(
                "w-80 p-1 mt-1.5 bg-elevated border border-border-default rounded-lg shadow-pop",
                "animate-in-pop"
              )}
            >
              <DropdownMenuLabel className="px-2 py-1.5 text-caption text-text-tertiary">
                Notifications
              </DropdownMenuLabel>
              <DropdownMenuSeparator className="my-1 bg-border-subtle" />
              <div className="max-h-80 overflow-y-auto scrollbar-thin">
                <DropdownMenuItem className="flex flex-col items-start gap-0.5 px-2 py-2 rounded-md cursor-pointer focus:bg-white/[0.04]">
                  <div className="flex items-center gap-2 w-full">
                    <span className="h-1.5 w-1.5 rounded-full bg-success" />
                    <span className="text-[13px] font-medium text-text-primary">
                      Workflow completed
                    </span>
                    <span className="ml-auto text-mono text-text-tertiary">2m</span>
                  </div>
                  <p className="text-[12px] text-text-secondary pl-3.5">
                    "Invoice Processing" finished successfully
                  </p>
                </DropdownMenuItem>
                <DropdownMenuItem className="flex flex-col items-start gap-0.5 px-2 py-2 rounded-md cursor-pointer focus:bg-white/[0.04]">
                  <div className="flex items-center gap-2 w-full">
                    <span className="h-1.5 w-1.5 rounded-full bg-danger" />
                    <span className="text-[13px] font-medium text-text-primary">
                      Execution failed
                    </span>
                    <span className="ml-auto text-mono text-text-tertiary">15m</span>
                  </div>
                  <p className="text-[12px] text-text-secondary pl-3.5">
                    "Data Extraction" hit a timeout error
                  </p>
                </DropdownMenuItem>
              </div>
              <DropdownMenuSeparator className="my-1 bg-border-subtle" />
              <DropdownMenuItem className="justify-center text-[12px] text-brand focus:bg-white/[0.04] rounded-md">
                View all notifications
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>

          {/* Avatar */}
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <button
                type="button"
                className={cn(
                  "h-7 w-7 ml-1 rounded-full flex items-center justify-center",
                  "bg-brand text-white text-[11px] font-semibold",
                  "ring-1 ring-border-subtle hover:ring-border-strong",
                  "transition-shadow duration-150"
                )}
                aria-label="User menu"
              >
                {initials}
              </button>
            </DropdownMenuTrigger>
            <DropdownMenuContent
              align="end"
              className={cn(
                "w-60 p-1 mt-1.5 bg-elevated border border-border-default rounded-lg shadow-pop",
                "animate-in-pop"
              )}
            >
              <DropdownMenuLabel className="px-2 py-2">
                <div className="flex flex-col gap-0.5">
                  <p className="text-[13px] font-medium text-text-primary truncate">
                    {user?.full_name || "User"}
                  </p>
                  <p className="text-[12px] text-text-tertiary truncate">
                    {user?.email || ""}
                  </p>
                </div>
              </DropdownMenuLabel>
              <DropdownMenuSeparator className="my-1 bg-border-subtle" />
              <DropdownMenuItem
                className="px-2 py-1.5 rounded-md text-[13px] text-text-secondary focus:text-text-primary focus:bg-white/[0.04] cursor-pointer"
                onSelect={() => router.push("/settings")}
              >
                <UserIcon className="mr-2 h-3.5 w-3.5" strokeWidth={2} />
                Profile
              </DropdownMenuItem>
              <DropdownMenuItem
                className="px-2 py-1.5 rounded-md text-[13px] text-text-secondary focus:text-text-primary focus:bg-white/[0.04] cursor-pointer"
                onSelect={() => router.push("/settings")}
              >
                <SettingsIcon className="mr-2 h-3.5 w-3.5" strokeWidth={2} />
                Settings
              </DropdownMenuItem>
              <DropdownMenuSeparator className="my-1 bg-border-subtle" />
              <DropdownMenuItem
                className="px-2 py-1.5 rounded-md text-[13px] text-danger focus:bg-danger-soft cursor-pointer"
                onSelect={() => logout()}
              >
                <LogOut className="mr-2 h-3.5 w-3.5" strokeWidth={2} />
                Log out
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
      </div>
    </header>
  );
}
