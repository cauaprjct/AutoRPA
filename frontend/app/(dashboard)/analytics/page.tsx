"use client";

/**
 * Analytics Dashboard Page
 * 
 * Displays comprehensive analytics with charts and metrics:
 * - Executions by day (line chart)
 * - Success rate (pie chart)
 * - Top workflows (bar chart)
 * - Average duration (bar chart)
 * - Failures by node type (bar chart)
 */

import * as React from "react";
import { ProtectedRoute } from "@/components/auth";
import {
  Calendar,
  TrendingUp,
  BarChart3,
  Clock,
  AlertTriangle,
  Loader2,
  Download,
} from "lucide-react";
import {
  LineChart,
  Line,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import {
  getExecutionsByDay,
  getSuccessRate,
  getTopWorkflows,
  getAverageDuration,
  getFailuresByNodeType,
  type ExecutionsByDayResponse,
  type SuccessRateResponse,
  type TopWorkflowsResponse,
  type AverageDurationResponse,
  type FailuresByNodeTypeResponse,
} from "@/lib/api/analytics";
import { cn } from "@/lib/utils";

/* ──────────────────────────────────────────────────────────────────────── */
/*  Types & Helpers                                                        */
/* ──────────────────────────────────────────────────────────────────────── */

type Period = "7d" | "30d" | "90d" | "custom";

function formatDate(date: Date): string {
  return date.toISOString().split("T")[0];
}

function getPeriodDates(period: Period): { start: string; end: string } {
  const end = new Date();
  const start = new Date();

  switch (period) {
    case "7d":
      start.setDate(end.getDate() - 7);
      break;
    case "30d":
      start.setDate(end.getDate() - 30);
      break;
    case "90d":
      start.setDate(end.getDate() - 90);
      break;
    default:
      start.setDate(end.getDate() - 7);
  }

  return {
    start: formatDate(start),
    end: formatDate(end),
  };
}

function formatDuration(seconds: number): string {
  if (seconds < 60) return `${seconds.toFixed(1)}s`;
  if (seconds < 3600) return `${(seconds / 60).toFixed(1)}m`;
  return `${(seconds / 3600).toFixed(1)}h`;
}

/* ──────────────────────────────────────────────────────────────────────── */
/*  Components                                                             */
/* ──────────────────────────────────────────────────────────────────────── */

interface StatCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon: React.ComponentType<{ className?: string; strokeWidth?: number }>;
  trend?: "up" | "down" | "neutral";
}

function StatCard({ title, value, subtitle, icon: Icon, trend }: StatCardProps) {
  const trendColors = {
    up: "text-success",
    down: "text-danger",
    neutral: "text-text-tertiary",
  };

  return (
    <div className="rounded-lg bg-surface border border-border-subtle p-5">
      <div className="flex items-center justify-between mb-3">
        <span className="text-caption text-text-tertiary">{title}</span>
        <Icon className="h-4 w-4 text-text-tertiary" strokeWidth={2} />
      </div>
      <div className="space-y-1">
        <div className="text-display text-text-primary">{value}</div>
        {subtitle && (
          <div className={cn("text-[12px]", trend ? trendColors[trend] : "text-text-tertiary")}>
            {subtitle}
          </div>
        )}
      </div>
    </div>
  );
}

interface ChartCardProps {
  title: string;
  children: React.ReactNode;
  loading?: boolean;
}

function ChartCard({ title, children, loading }: ChartCardProps) {
  return (
    <div className="rounded-lg bg-surface border border-border-subtle">
      <div className="h-10 px-4 border-b border-border-subtle flex items-center">
        <h3 className="text-[13px] font-semibold text-text-primary tracking-[-0.01em]">
          {title}
        </h3>
      </div>
      <div className="p-4">
        {loading ? (
          <div className="h-[300px] flex items-center justify-center">
            <Loader2 className="h-5 w-5 animate-spin text-text-tertiary" strokeWidth={2} />
          </div>
        ) : (
          children
        )}
      </div>
    </div>
  );
}

/* ──────────────────────────────────────────────────────────────────────── */
/*  Main Page                                                              */
/* ──────────────────────────────────────────────────────────────────────── */

export default function AnalyticsPage() {
  const [period, setPeriod] = React.useState<Period>("7d");
  const [loading, setLoading] = React.useState(true);
  const [error, setError] = React.useState<string | null>(null);

  const [executionsByDay, setExecutionsByDay] = React.useState<ExecutionsByDayResponse | null>(null);
  const [successRate, setSuccessRate] = React.useState<SuccessRateResponse | null>(null);
  const [topWorkflows, setTopWorkflows] = React.useState<TopWorkflowsResponse | null>(null);
  const [avgDuration, setAvgDuration] = React.useState<AverageDurationResponse | null>(null);
  const [failuresByNode, setFailuresByNode] = React.useState<FailuresByNodeTypeResponse | null>(null);

  const loadAnalytics = React.useCallback(async () => {
    setLoading(true);
    setError(null);

    try {
      const dates = getPeriodDates(period);

      const [execByDay, success, topWf, avgDur, failures] = await Promise.all([
        getExecutionsByDay(dates),
        getSuccessRate(dates),
        getTopWorkflows({ ...dates, limit: 10 }),
        getAverageDuration(dates),
        getFailuresByNodeType(dates),
      ]);

      setExecutionsByDay(execByDay);
      setSuccessRate(success);
      setTopWorkflows(topWf);
      setAvgDuration(avgDur);
      setFailuresByNode(failures);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load analytics");
    } finally {
      setLoading(false);
    }
  }, [period]);

  React.useEffect(() => {
    loadAnalytics();
  }, [loadAnalytics]);

  // Chart colors
  const COLORS = {
    completed: "#10b981", // success
    failed: "#ef4444", // danger
    cancelled: "#6b7280", // gray
    primary: "#8b5cf6", // brand
  };

  const PIE_COLORS = [COLORS.completed, COLORS.failed, COLORS.cancelled];

  return (
    <ProtectedRoute>
      <div className="space-y-6 animate-in-fast">
        {/* Header */}
        <div className="flex items-end justify-between gap-4">
          <div>
            <p className="text-caption text-text-tertiary mb-1.5">Insights</p>
            <h1 className="text-display text-text-primary">Analytics</h1>
            <p className="mt-1.5 text-body text-text-secondary max-w-xl">
              Comprehensive metrics and insights into your workflow executions, performance, and reliability.
            </p>
          </div>

          <div className="flex items-center gap-2">
            {/* Period selector */}
            <div className="flex items-center gap-1 rounded-lg bg-elevated border border-border-subtle p-1">
              {(["7d", "30d", "90d"] as const).map((p) => (
                <button
                  key={p}
                  onClick={() => setPeriod(p)}
                  className={cn(
                    "px-3 h-7 rounded-md text-[12px] font-medium transition-colors",
                    period === p
                      ? "bg-surface text-text-primary shadow-sm"
                      : "text-text-tertiary hover:text-text-primary"
                  )}
                >
                  {p === "7d" ? "7 days" : p === "30d" ? "30 days" : "90 days"}
                </button>
              ))}
            </div>

            {/* Export button */}
            <button
              className={cn(
                "inline-flex items-center gap-2 h-8 px-3 rounded-lg",
                "bg-elevated border border-border-subtle",
                "text-[12px] font-medium text-text-primary",
                "hover:bg-surface transition-colors"
              )}
            >
              <Download className="h-3.5 w-3.5" strokeWidth={2} />
              Export
            </button>
          </div>
        </div>

        {error && (
          <div className="rounded-lg border border-danger/30 bg-danger-soft px-4 py-2.5 text-[13px] text-danger">
            {error}
          </div>
        )}

        {loading && !successRate ? (
          <div className="flex items-center justify-center py-20">
            <Loader2 className="h-5 w-5 animate-spin text-text-tertiary" strokeWidth={2} />
            <span className="ml-2 text-[13px] text-text-tertiary">Loading analytics...</span>
          </div>
        ) : (
          <>
            {/* Stats Grid */}
            {successRate && (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                <StatCard
                  title="Total Executions"
                  value={successRate.total_executions}
                  subtitle={`${period === "7d" ? "Last 7 days" : period === "30d" ? "Last 30 days" : "Last 90 days"}`}
                  icon={BarChart3}
                />
                <StatCard
                  title="Success Rate"
                  value={`${successRate.success_rate.toFixed(1)}%`}
                  subtitle={`${successRate.completed} completed`}
                  icon={TrendingUp}
                  trend={successRate.success_rate >= 90 ? "up" : successRate.success_rate >= 70 ? "neutral" : "down"}
                />
                <StatCard
                  title="Failed"
                  value={successRate.failed}
                  subtitle={`${((successRate.failed / successRate.total_executions) * 100).toFixed(1)}% of total`}
                  icon={AlertTriangle}
                  trend={successRate.failed === 0 ? "up" : "down"}
                />
                <StatCard
                  title="Avg Duration"
                  value={avgDuration?.data[0] ? formatDuration(avgDuration.data[0].avg_duration_seconds) : "N/A"}
                  subtitle="Per execution"
                  icon={Clock}
                />
              </div>
            )}

            {/* Charts Grid */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              {/* Executions by Day */}
              <ChartCard title="Executions by Day" loading={!executionsByDay}>
                {executionsByDay && (
                  <ResponsiveContainer width="100%" height={300}>
                    <LineChart data={executionsByDay.data}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#2a2a2a" />
                      <XAxis
                        dataKey="date"
                        stroke="#6b7280"
                        style={{ fontSize: 11 }}
                        tickFormatter={(value) => new Date(value).toLocaleDateString("en-US", { month: "short", day: "numeric" })}
                      />
                      <YAxis stroke="#6b7280" style={{ fontSize: 11 }} />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: "#1a1a1a",
                          border: "1px solid #2a2a2a",
                          borderRadius: "8px",
                          fontSize: 12,
                        }}
                      />
                      <Legend wrapperStyle={{ fontSize: 11 }} />
                      <Line type="monotone" dataKey="completed" stroke={COLORS.completed} strokeWidth={2} name="Completed" />
                      <Line type="monotone" dataKey="failed" stroke={COLORS.failed} strokeWidth={2} name="Failed" />
                      <Line type="monotone" dataKey="total" stroke={COLORS.primary} strokeWidth={2} name="Total" />
                    </LineChart>
                  </ResponsiveContainer>
                )}
              </ChartCard>

              {/* Success Rate Pie */}
              <ChartCard title="Status Distribution" loading={!successRate}>
                {successRate && (
                  <ResponsiveContainer width="100%" height={300}>
                    <PieChart>
                      <Pie
                        data={[
                          { name: "Completed", value: successRate.completed },
                          { name: "Failed", value: successRate.failed },
                          { name: "Cancelled", value: successRate.cancelled },
                        ]}
                        cx="50%"
                        cy="50%"
                        labelLine={false}
                        label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                        outerRadius={80}
                        fill="#8884d8"
                        dataKey="value"
                      >
                        {PIE_COLORS.map((color, index) => (
                          <Cell key={`cell-${index}`} fill={color} />
                        ))}
                      </Pie>
                      <Tooltip
                        contentStyle={{
                          backgroundColor: "#1a1a1a",
                          border: "1px solid #2a2a2a",
                          borderRadius: "8px",
                          fontSize: 12,
                        }}
                      />
                    </PieChart>
                  </ResponsiveContainer>
                )}
              </ChartCard>

              {/* Top Workflows */}
              <ChartCard title="Top Workflows" loading={!topWorkflows}>
                {topWorkflows && (
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={topWorkflows.data.slice(0, 5)} layout="vertical">
                      <CartesianGrid strokeDasharray="3 3" stroke="#2a2a2a" />
                      <XAxis type="number" stroke="#6b7280" style={{ fontSize: 11 }} />
                      <YAxis
                        type="category"
                        dataKey="workflow_name"
                        stroke="#6b7280"
                        style={{ fontSize: 11 }}
                        width={120}
                      />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: "#1a1a1a",
                          border: "1px solid #2a2a2a",
                          borderRadius: "8px",
                          fontSize: 12,
                        }}
                      />
                      <Bar dataKey="execution_count" fill={COLORS.primary} name="Executions" />
                    </BarChart>
                  </ResponsiveContainer>
                )}
              </ChartCard>

              {/* Failures by Node Type */}
              <ChartCard title="Failures by Node Type" loading={!failuresByNode}>
                {failuresByNode && (
                  <ResponsiveContainer width="100%" height={300}>
                    <BarChart data={failuresByNode.data.slice(0, 8)}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#2a2a2a" />
                      <XAxis dataKey="node_type" stroke="#6b7280" style={{ fontSize: 11 }} />
                      <YAxis stroke="#6b7280" style={{ fontSize: 11 }} />
                      <Tooltip
                        contentStyle={{
                          backgroundColor: "#1a1a1a",
                          border: "1px solid #2a2a2a",
                          borderRadius: "8px",
                          fontSize: 12,
                        }}
                      />
                      <Bar dataKey="failure_count" fill={COLORS.failed} name="Failures" />
                    </BarChart>
                  </ResponsiveContainer>
                )}
              </ChartCard>
            </div>

            {/* Average Duration Table */}
            {avgDuration && avgDuration.data.length > 0 && (
              <div className="rounded-lg bg-surface border border-border-subtle">
                <div className="h-10 px-4 border-b border-border-subtle flex items-center">
                  <h3 className="text-[13px] font-semibold text-text-primary tracking-[-0.01em]">
                    Average Duration by Workflow
                  </h3>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full">
                    <thead>
                      <tr className="border-b border-border-subtle">
                        <th className="text-left px-4 py-2 text-[11px] font-medium text-text-tertiary uppercase tracking-wider">
                          Workflow
                        </th>
                        <th className="text-right px-4 py-2 text-[11px] font-medium text-text-tertiary uppercase tracking-wider">
                          Avg
                        </th>
                        <th className="text-right px-4 py-2 text-[11px] font-medium text-text-tertiary uppercase tracking-wider">
                          Min
                        </th>
                        <th className="text-right px-4 py-2 text-[11px] font-medium text-text-tertiary uppercase tracking-wider">
                          Max
                        </th>
                        <th className="text-right px-4 py-2 text-[11px] font-medium text-text-tertiary uppercase tracking-wider">
                          Executions
                        </th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-border-subtle">
                      {avgDuration.data.slice(0, 10).map((item, idx) => (
                        <tr key={idx} className="hover:bg-white/[0.025] transition-colors">
                          <td className="px-4 py-3 text-[13px] text-text-primary">
                            {item.workflow_name || "Unknown"}
                          </td>
                          <td className="px-4 py-3 text-[13px] text-text-primary text-right font-mono">
                            {formatDuration(item.avg_duration_seconds)}
                          </td>
                          <td className="px-4 py-3 text-[13px] text-text-tertiary text-right font-mono">
                            {formatDuration(item.min_duration_seconds)}
                          </td>
                          <td className="px-4 py-3 text-[13px] text-text-tertiary text-right font-mono">
                            {formatDuration(item.max_duration_seconds)}
                          </td>
                          <td className="px-4 py-3 text-[13px] text-text-tertiary text-right">
                            {item.total_executions}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            )}
          </>
        )}
      </div>
    </ProtectedRoute>
  );
}
