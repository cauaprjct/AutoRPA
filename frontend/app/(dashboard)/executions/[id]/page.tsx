'use client';
import { useCallback, useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { ProtectedRoute } from '@/components/auth';
import { UserRole } from '@/features/auth/types/auth.types';
import { Button } from '@/components/ui/button';
import { getExecution, type Execution, type ExecutionStep } from '@/lib/api/executions';
import { ArrowLeft, Clock, CheckCircle, XCircle, AlertCircle, Loader2, Camera, Maximize2, Download, X, Terminal, Play, Square } from 'lucide-react';

function StatusIcon({ status }: { status: string }) {
  if (status === 'running') return <Loader2 className="h-5 w-5 animate-spin text-blue-500" />;
  if (status === 'completed') return <CheckCircle className="h-5 w-5 text-green-500" />;
  if (status === 'failed') return <XCircle className="h-5 w-5 text-red-500" />;
  if (status === 'cancelled') return <AlertCircle className="h-5 w-5 text-yellow-500" />;
  return <Clock className="h-5 w-5 text-gray-400" />;
}

function StatusBadge({ status }: { status: string }) {
  const colors: Record<string, string> = {
    running: 'bg-blue-100 text-blue-800 border-blue-200',
    completed: 'bg-green-100 text-green-800 border-green-200',
    failed: 'bg-red-100 text-red-800 border-red-200',
    cancelled: 'bg-yellow-100 text-yellow-800 border-yellow-200',
    pending: 'bg-gray-100 text-gray-800 border-gray-200',
  };
  return (
    <span className={`inline-flex items-center gap-1 rounded-full border px-3 py-1 text-xs font-semibold ${colors[status] || colors.pending}`}>
      <StatusIcon status={status} />
      {status.charAt(0).toUpperCase() + status.slice(1)}
    </span>
  );
}

export default function ExecutionDetailPage() {
  const params = useParams();
  const router = useRouter();
  const executionId = params.id as string;

  const [execution, setExecution] = useState<Execution | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [screenshotFullscreen, setScreenshotFullscreen] = useState<string | null>(null);

  const fetchExecution = useCallback(async () => {
    try {
      setError(null);
      const data = await getExecution(executionId);
      setExecution(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to load execution');
    } finally {
      setLoading(false);
    }
  }, [executionId]);

  useEffect(() => {
    fetchExecution();
  }, [fetchExecution]);

  // WebSocket for real-time updates
  useEffect(() => {
    if (!execution || execution.status !== 'running') return;

    const ws = new WebSocket(
      `${process.env.NEXT_PUBLIC_API_URL?.replace('http', 'ws') || 'ws://localhost:8000'}/ws/executions/${executionId}`
    );

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        if (data.type === 'execution_update') {
          // Re-fetch full execution on update
          fetchExecution();
        }
      } catch {
        // ignore
      }
    };

    return () => ws.close();
  }, [execution?.status, executionId, fetchExecution]);

  // Auto-refresh for running executions
  useEffect(() => {
    if (!execution || execution.status !== 'running') return;
    const interval = setInterval(fetchExecution, 3000);
    return () => clearInterval(interval);
  }, [execution?.status, fetchExecution]);

  if (loading) {
    return (
      <ProtectedRoute requiredRoles={[UserRole.ADMIN, UserRole.DEVELOPER, UserRole.VIEWER]}>
        <div className="flex items-center justify-center min-h-[400px]">
          <Loader2 className="h-8 w-8 animate-spin text-muted-foreground" />
        </div>
      </ProtectedRoute>
    );
  }

  if (error || !execution) {
    return (
      <ProtectedRoute requiredRoles={[UserRole.ADMIN, UserRole.DEVELOPER, UserRole.VIEWER]}>
        <div className="space-y-4">
          <Button variant="outline" onClick={() => router.push('/executions')}>
            <ArrowLeft className="h-4 w-4 mr-2" /> Back to Executions
          </Button>
          <div className="rounded-md border border-red-200 bg-red-50 p-4 text-red-700">
            {error || 'Execution not found'}
          </div>
        </div>
      </ProtectedRoute>
    );
  }

  const completedSteps = execution.steps.filter((s) => s.status === 'completed').length;
  const totalSteps = execution.steps.length;
  const progress = totalSteps > 0 ? (completedSteps / totalSteps) * 100 : 0;

  return (
    <ProtectedRoute requiredRoles={[UserRole.ADMIN, UserRole.DEVELOPER, UserRole.VIEWER]}>
      <div className="space-y-6">
        {/* Header */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Button variant="outline" size="sm" onClick={() => router.push('/executions')}>
              <ArrowLeft className="h-4 w-4 mr-2" /> Back
            </Button>
            <div>
              <h1 className="text-2xl font-bold">Execution {executionId.slice(0, 8)}</h1>
              <p className="text-muted-foreground text-sm mt-1">
                Workflow: {execution.workflow_id.slice(0, 8)}...
              </p>
            </div>
          </div>
          <StatusBadge status={execution.status} />
        </div>

        {/* Progress Bar */}
        {execution.status === 'running' && (
          <div className="space-y-1">
            <div className="flex justify-between text-xs text-muted-foreground">
              <span>Progress</span>
              <span>{completedSteps}/{totalSteps} steps</span>
            </div>
            <div className="h-2 bg-muted rounded-full overflow-hidden">
              <div
                className="h-full bg-blue-500 rounded-full transition-all duration-500"
                style={{ width: `${progress}%` }}
              />
            </div>
          </div>
        )}

        {/* Info Grid */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="border rounded-lg p-4">
            <p className="text-xs text-muted-foreground">Started</p>
            <p className="text-sm font-medium">
              {execution.started_at ? new Date(execution.started_at).toLocaleString() : 'N/A'}
            </p>
          </div>
          <div className="border rounded-lg p-4">
            <p className="text-xs text-muted-foreground">Completed</p>
            <p className="text-sm font-medium">
              {execution.completed_at ? new Date(execution.completed_at).toLocaleString() : 'N/A'}
            </p>
          </div>
          <div className="border rounded-lg p-4">
            <p className="text-xs text-muted-foreground">Duration</p>
            <p className="text-sm font-medium">
              {execution.started_at && execution.completed_at
                ? `${((new Date(execution.completed_at).getTime() - new Date(execution.started_at).getTime()) / 1000).toFixed(1)}s`
                : execution.status === 'running'
                  ? 'Running...'
                  : 'N/A'}
            </p>
          </div>
          <div className="border rounded-lg p-4">
            <p className="text-xs text-muted-foreground">Steps</p>
            <p className="text-sm font-medium">{completedSteps}/{totalSteps}</p>
          </div>
        </div>

        {/* Error Message */}
        {execution.error_message && (
          <div className="rounded-md border border-red-200 bg-red-50 p-4">
            <p className="text-xs text-red-500 font-medium mb-1">Error</p>
            <p className="text-sm text-red-700">{execution.error_message}</p>
          </div>
        )}

        {/* Steps Timeline */}
        <div className="border rounded-lg">
          <div className="bg-muted/50 px-4 py-3 border-b">
            <h3 className="font-medium">Execution Steps</h3>
          </div>
          <div className="divide-y">
            {execution.steps.map((step: ExecutionStep, index: number) => (
              <div key={step.id} className="px-4 py-4">
                <div className="flex items-start gap-3">
                  {/* Timeline connector */}
                  <div className="flex flex-col items-center">
                    <StatusIcon status={step.status} />
                    {index < execution.steps.length - 1 && (
                      <div className={`w-0.5 h-8 mt-1 ${
                        step.status === 'completed' ? 'bg-green-300' :
                        step.status === 'failed' ? 'bg-red-300' : 'bg-gray-200'
                      }`} />
                    )}
                  </div>

                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1">
                      <span className="font-medium capitalize">{step.node_type}</span>
                      <span className="text-xs text-muted-foreground">#{index + 1}</span>
                      <span className="text-xs text-muted-foreground">({step.node_id})</span>
                      {step.status === 'completed' && step.completed_at && step.started_at && (
                        <span className="text-xs text-muted-foreground">
                          {((new Date(step.completed_at).getTime() - new Date(step.started_at).getTime()) / 1000).toFixed(1)}s
                        </span>
                      )}
                    </div>

                    {step.error_message && (
                      <p className="text-xs text-red-600 mb-2">{step.error_message}</p>
                    )}

                    {/* Output Data */}
                    {Object.keys(step.output_data).length > 0 && (
                      <div className="mb-2 text-xs bg-muted rounded p-2 font-mono overflow-x-auto">
                        <div className="flex items-center gap-1 text-muted-foreground mb-1">
                          <Terminal className="h-3 w-3" /> Output
                        </div>
                        <pre className="whitespace-pre-wrap">{JSON.stringify(step.output_data, null, 2)}</pre>
                      </div>
                    )}

                    {/* Screenshot */}
                    {step.screenshot_url && (
                      <div className="mt-2 space-y-1">
                        <div className="flex items-center gap-2">
                          <Camera className="h-3 w-3 text-muted-foreground" />
                          <span className="text-xs text-muted-foreground">Screenshot</span>
                          <button
                            onClick={() => setScreenshotFullscreen(step.screenshot_url || null)}
                            className="text-xs text-blue-500 hover:text-blue-700 flex items-center gap-1"
                          >
                            <Maximize2 className="h-3 w-3" /> View Full
                          </button>
                        </div>
                        <div className="border rounded overflow-hidden bg-muted/30">
                          <img
                            src={step.screenshot_url}
                            alt={`Step ${index + 1}: ${step.node_type}`}
                            className="w-full h-auto max-h-48 object-top cursor-pointer hover:opacity-80 transition-opacity"
                            onClick={() => setScreenshotFullscreen(step.screenshot_url || null)}
                          />
                        </div>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Screenshot Fullscreen Viewer */}
      {screenshotFullscreen && (
        <div
          className="fixed inset-0 z-50 bg-black/90 flex items-center justify-center p-4"
          onClick={() => setScreenshotFullscreen(null)}
        >
          <button
            className="absolute top-4 right-4 text-white/70 hover:text-white z-10"
            onClick={() => setScreenshotFullscreen(null)}
          >
            <X className="h-8 w-8" />
          </button>
          <a
            href={screenshotFullscreen}
            download="screenshot.png"
            className="absolute top-4 right-16 text-white/70 hover:text-white z-10"
            onClick={(e) => e.stopPropagation()}
          >
            <Download className="h-6 w-6" />
          </a>
          <img
            src={screenshotFullscreen}
            alt="Screenshot fullscreen"
            className="max-w-full max-h-full object-contain"
            onClick={(e) => e.stopPropagation()}
          />
        </div>
      )}
    </ProtectedRoute>
  );
}
