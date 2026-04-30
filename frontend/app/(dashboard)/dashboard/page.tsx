"use client";

/**
 * Dashboard — Linear-inspired (see design-system/DESIGN.md)
 *
 * - Page eyebrow + display title
 * - 4 stat tiles (border-only cards, tight numerals)
 * - Recent Workflows / Executions tables
 * - Square status chips with semantic colors
 */

import * as React from "react";
import Link from "next/link";
import {
  Workflow as WorkflowIcon,
  Play,
  CheckCircle2,
  XCircle,
  Clock,
  Loader2,
  ArrowRight,
  Plus,
  Bot,
  ArrowUpRight,
} from "lucide-react";
import { ProtectedRoute } from "@/components/auth";
import { listWorkflows, type Workflow } from "@/lib/api/workflows";
import {
  listExecutions,
  type ExecutionListItem,
} from "@/lib/api/executions";
import { useAuth } from "@/features/auth";
import { cn } from "@/lib/utils";

/* ──────────────────────────────────────────────────────────────────────── */
/*  Helpers                                                                */
/* ──────────────────────────────────────────────────────────────────────── */

function formatRelative(dateStr: string): string {
  const d = new Date(dateStr);
  const diff = Date.now() - d.getTime();
  const min = Math.floor(diff / 60_000);
  if (min < 1) return "just now";
  if (min < 60) return `${min}m ago`;
  const h = Math.floor(min / 60);
  if (h < 24) return `${h}h ago`;
  const days = Math.floor(h / 24);
  if (days < 7) return `${days}d ago`;
  return d.toLocaleDateString();
}

/* ──────────────────────────────────────────────────────────────────────── */
/*  Sub-components                                                         */
/* ──────────────────────────────────────────────────────────────────────── */

interface StatTileProps {
  label: string;
  value: number | string;
  delta?: string;
  tone?: "default" | "success" | "danger" | "warning" | "info";
  icon: React.ComponentType<{ className?: string; strokeWidth?: number }>;
}

function StatTile({
  label,
  value,
  delta,
  tone = "default",
  icon: Icon,
}: StatTileProps) {
  const toneMap: Record<NonNullable<StatTileProps["tone"]>, string> = {
    default: "text-text-tertiary",
    success: "text-success",
    danger: "text-danger",
    warning: "text-warning",
    info: "text-brand",
  };

  return (
    <div
      className={cn(
        "rounded-lg bg-surface border border-border-subtle p-5",
        "transition-colors duration-150 hover:border-border-default"
      )}
    >
      <div className="flex items-center justify-between">
        <span className="text-caption text-text-tertiary">{label}</span>
        <Icon className={cn("h-3.5 w-3.5", toneMap[tone])} strokeWidth={2} />
      </div>
      <div className="mt-3 flex items-baseline gap-2">
        <span className="text-display tnum text-text-primary">{value}</span>
        {delta && (
          <span className="text-[12px] text-text-tertiary tnum">{delta}</span>
        )}
      </div>
    </div>
  );
}

type Status = ExecutionListItem["status"];

function StatusChip({ status }: { status: Status }) {
  const map: Record<
    string,
    { label: string; bg: string; fg: string; icon: React.ReactNode }
  > = {
    completed: {
      label: "Completed",
      bg: "bg-success-soft",
      fg: "text-success",
      icon: <CheckCircle2 className="h-2.5 w-2.5" strokeWidth={2.5} />,
    },
    failed: {
      label: "Failed",
      bg: "bg-danger-soft",
      fg: "text-danger",
      icon: <XCircle className="h-2.5 w-2.5" strokeWidth={2.5} />,
    },
    running: {
      label: "Running",
      bg: "bg-info-soft",
      fg: "text-brand",
      icon: <Loader2 className="h-2.5 w-2.5 animate-spin" strokeWidth={2.5} />,
    },
    pending: {
      label: "Pending",
      bg: "bg-warning-soft",
      fg: "text-warning",
      icon: <Clock className="h-2.5 w-2.5" strokeWidth={2.5} />,
    },
    cancelled: {
      label: "Cancelled",
      bg: "bg-elevated",
      fg: "text-text-tertiary",
      icon: <XCircle className="h-2.5 w-2.5" strokeWidth={2.5} />,
    },
  };
  const c = map[status] ?? map.pending;
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 h-5 px-1.5 rounded-[4px]",
        "text-[11px] font-medium tracking-[0.02em]",
        c.bg,
        c.fg
      )}
    >
      {c.icon}
      <span>{c.label}</span>
    </span>
  );
}

function WorkflowStatusChip({ status }: { status: string }) {
  const map: Record<string, { bg: string; fg: string; label: string }> = {
    active: { bg: "bg-success-soft", fg: "text-success", label: "Active" },
    draft: { bg: "bg-warning-soft", fg: "text-warning", label: "Draft" },
    archived: { bg: "bg-elevated", fg: "text-text-tertiary", label: "Archived" },
  };
  const c = map[status] ?? map.draft;
  return (
    <span
      className={cn(
        "inline-flex items-center h-5 px-1.5 rounded-[4px]",
        "text-[11px] font-medium tracking-[0.02em]",
        c.bg,
        c.fg
      )}
    >
      {c.label}
    </span>
  );
}

interface QuickActionProps {
  href: string;
  title: string;
  description: string;
  icon: React.ComponentType<{ className?: string; strokeWidth?: number }>;
}

function QuickAction({ href, title, description, icon: Icon }: QuickActionProps) {
  return (
    <Link
      href={href}
      className={cn(
        "group rounded-lg bg-surface border border-border-subtle p-4",
        "flex items-center gap-3",
        "transition-colors duration-150 hover:border-border-default"
      )}
    >
      <div className="h-8 w-8 rounded-md bg-brand-soft flex items-center justify-center shrink-0">
        <Icon className="h-4 w-4 text-brand" strokeWidth={2} />
      </div>
      <div className="flex-1 min-w-0">
        <p className="text-[13px] font-medium text-text-primary tracking-[-0.005em]">
          {title}
        </p>
        <p className="text-[12px] text-text-tertiary truncate">{description}</p>
      </div>
      <ArrowUpRight
        className="h-4 w-4 text-text-tertiary group-hover:text-text-primary transition-colors"
        strokeWidth={2}
      />
    </Link>
  );
}

interface SectionCardProps {
  title: string;
  href: string;
  children: React.ReactNode;
}

function SectionCard({ title, href, children }: SectionCardProps) {
  return (
    <section className="rounded-lg bg-surface border border-border-subtle">
      <header className="flex items-center justify-between h-10 px-4 border-b border-border-subtle">
        <h3 className="text-[13px] font-semibold text-text-primary tracking-[-0.01em]">
          {title}
        </h3>
        <Link
          href={href}
          className={cn(
            "inline-flex items-center gap-1 text-[12px] text-text-tertiary",
            "hover:text-text-primary transition-colors"
          )}
        >
          View all
          <ArrowRight className="h-3 w-3" strokeWidth={2} />
        </Link>
      </header>
      <div>{children}</div>
    </section>
  );
}

/* ──────────────────────────────────────────────────────────────────────── */
/*  Page                                                                   */
/* ──────────────────────────────────────────────────────────────────────── */

export default function DashboardPage() {
  const { user } = useAuth();
  const [workflows, setWorkflows] = React.useState<Workflow[]>([]);
  const [executions, setExecutions] = React.useState<ExecutionListItem[]>([]);
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  React.useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        const [wfRes, exList] = await Promise.all([
          listWorkflows(),
          listExecutions(),
        ]);
        if (!cancelled) {
          setWorkflows(wfRes.items);
          setExecutions(exList);
        }
      } catch (err) {
        if (!cancelled)
          setError(
            err instanceof Error ? err.message : "Failed to load dashboard"
          );
      } finally {
        if (!cancelled) setLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const totalWorkflows = workflows.length;
  const activeWorkflows = workflows.filter((w) => w.status === "active").length;
  const totalExecutions = executions.length;
  const successful = executions.filter((e) => e.status === "completed").length;
  const running = executions.filter((e) => e.status === "running").length;
  const failed = executions.filter((e) => e.status === "failed").length;
  const successRate =
    totalExecutions > 0 ? Math.round((successful / totalExecutions) * 100) : 0;

  const recentExecutions = [...executions]
    .sort(
      (a, b) =>
        new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
    )
    .slice(0, 5);

  const recentWorkflows = [...workflows]
    .sort(
      (a, b) =>
        new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime()
    )
    .slice(0, 5);

  const firstName = user?.full_name?.split(" ")[0];

  return (
    <ProtectedRoute>
      <div className="space-y-8 animate-in-fast">
        {/* Title block */}
        <div className="flex items-end justify-between gap-4">
          <div>
            <p className="text-caption text-text-tertiary mb-1.5">Overview</p>
            <h1 className="text-display text-text-primary">
              {firstName ? `Welcome back, ${firstName}.` : "Welcome back."}
            </h1>
            <p className="mt-1.5 text-body text-text-secondary max-w-xl">
              A high-level look at your automations, recent activity, and health
              of your workspace.
            </p>
          </div>
        </div>

        {error && (
          <div className="rounded-lg border border-danger/30 bg-danger-soft px-4 py-2.5 text-[13px] text-danger">
            {error}
          </div>
        )}

        {loading ? (
          <div className="flex items-center justify-center py-20 text-text-tertiary">
            <Loader2 className="h-4 w-4 animate-spin" strokeWidth={2} />
            <span className="ml-2 text-[13px]">Loading workspace…</span>
          </div>
        ) : (
          <>
            {/* Stat tiles */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              <StatTile
                label="Workflows"
                value={totalWorkflows}
                delta={`${activeWorkflows} active`}
                icon={WorkflowIcon}
              />
              <StatTile
                label="Executions"
                value={totalExecutions}
                delta={`${running} running`}
                icon={Play}
                tone="info"
              />
              <StatTile
                label="Success rate"
                value={`${successRate}%`}
                delta={`${successful} succeeded`}
                icon={CheckCircle2}
                tone="success"
              />
              <StatTile
                label="Failed"
                value={failed}
                delta={failed === 0 ? "all clear" : "needs review"}
                icon={XCircle}
                tone={failed === 0 ? "default" : "danger"}
              />
            </div>

            {/* Quick actions */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <QuickAction
                href="/workflows/builder"
                title="Create workflow"
                description="Drag-and-drop builder"
                icon={Plus}
              />
              <QuickAction
                href="/ai-agent"
                title="Generate with AI"
                description="Describe and let Claude build"
                icon={Bot}
              />
              <QuickAction
                href="/executions"
                title="Monitor executions"
                description="Real-time runs and logs"
                icon={Play}
              />
            </div>

            {/* Recent activity */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              <SectionCard title="Recent workflows" href="/workflows">
                {recentWorkflows.length === 0 ? (
                  <div className="px-4 py-10 text-center text-[13px] text-text-tertiary">
                    No workflows yet. Create your first one.
                  </div>
                ) : (
                  <ul className="divide-y divide-border-subtle">
                    {recentWorkflows.map((wf) => (
                      <li key={wf.id}>
                        <Link
                          href={`/workflows/builder?id=${wf.id}`}
                          className={cn(
                            "flex items-center gap-3 px-4 h-12",
                            "hover:bg-white/[0.025] transition-colors duration-120"
                          )}
                        >
                          <div className="h-6 w-6 rounded-md bg-elevated flex items-center justify-center shrink-0">
                            <WorkflowIcon
                              className="h-3 w-3 text-text-tertiary"
                              strokeWidth={2}
                            />
                          </div>
                          <div className="min-w-0 flex-1">
                            <p className="text-[13px] font-medium text-text-primary truncate tracking-[-0.005em]">
                              {wf.name}
                            </p>
                            <p className="text-[12px] text-text-tertiary truncate">
                              {wf.nodes.length} nodes ·{" "}
                              <span className="tnum">
                                {formatRelative(wf.updated_at)}
                              </span>
                            </p>
                          </div>
                          <WorkflowStatusChip status={wf.status} />
                        </Link>
                      </li>
                    ))}
                  </ul>
                )}
              </SectionCard>

              <SectionCard title="Recent executions" href="/executions">
                {recentExecutions.length === 0 ? (
                  <div className="px-4 py-10 text-center text-[13px] text-text-tertiary">
                    No executions yet.
                  </div>
                ) : (
                  <ul className="divide-y divide-border-subtle">
                    {recentExecutions.map((exec) => (
                      <li
                        key={exec.id}
                        className={cn(
                          "flex items-center gap-3 px-4 h-12",
                          "hover:bg-white/[0.025] transition-colors duration-120"
                        )}
                      >
                        <div className="h-6 w-6 rounded-md bg-elevated flex items-center justify-center shrink-0">
                          <Play
                            className="h-3 w-3 text-text-tertiary"
                            strokeWidth={2}
                          />
                        </div>
                        <div className="min-w-0 flex-1">
                          <p className="text-mono text-text-primary truncate">
                            {exec.id.slice(0, 8)}
                          </p>
                          <p className="text-[12px] text-text-tertiary truncate">
                            <span className="tnum">
                              {exec.completed_steps}/{exec.step_count}
                            </span>{" "}
                            steps ·{" "}
                            <span className="tnum">
                              {formatRelative(exec.created_at)}
                            </span>
                          </p>
                        </div>
                        <StatusChip status={exec.status} />
                      </li>
                    ))}
                  </ul>
                )}
              </SectionCard>
            </div>
          </>
        )}
      </div>
    </ProtectedRoute>
  );
}
