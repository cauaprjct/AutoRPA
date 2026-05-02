'use client';
import { useCallback, useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';
const WS_BASE = API_BASE.replace(/^http/, 'ws');
import { ProtectedRoute } from '@/components/auth';
import { UserRole } from '@/features/auth/types/auth.types';
import { Button } from '@/components/ui/button';
import { listExecutions, runExecution, cancelExecution, getExecution, type ExecutionListItem, type Execution, type ExecutionStep } from '@/lib/api/executions';
import { Play, Square, RefreshCw, Eye, Clock, CheckCircle, XCircle, AlertCircle, Loader2, ChevronRight, Terminal, Camera, Maximize2, Download, X } from 'lucide-react';
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from '@/components/ui/dialog';

function StatusIcon({ status }: { status: string }) {
  if (status === 'running') return <Loader2 className="h-4 w-4 animate-spin text-blue-500" />;
  if (status === 'completed') return <CheckCircle className="h-4 w-4 text-green-500" />;
  if (status === 'failed') return <XCircle className="h-4 w-4 text-red-500" />;
  if (status === 'cancelled') return <AlertCircle className="h-4 w-4 text-yellow-500" />;
  return <Clock className="h-4 w-4 text-gray-400" />;
}

export default function ExecutionsPage() {
  const router = useRouter();
  const [executions, setExecutions] = useState<ExecutionListItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedExecution, setSelectedExecution] = useState<Execution | null>(null);
  const [detailLoading, setDetailLoading] = useState(false);
  const [screenshotFullscreen, setScreenshotFullscreen] = useState<string | null>(null);

  const fetchExecutions = useCallback(async () => {
    try { setError(null); const data = await listExecutions(); setExecutions(data); }
    catch (err) { setError(err instanceof Error ? err.message : 'Failed to load'); }
    finally { setLoading(false); }
  }, []);

  const openExecutionDetails = async (id: string) => {
    setDetailLoading(true);
    try {
      const execution = await getExecution(id);
      setSelectedExecution(execution);
    } catch (err) {
      console.error('Failed to load execution details:', err);
    } finally {
      setDetailLoading(false);
    }
  };

  // Real-time WebSocket updates for running executions
  useEffect(() => {
    fetchExecutions();
  }, [fetchExecutions]);

  useEffect(() => {
    const sockets: WebSocket[] = [];
    executions
      .filter((e) => e.status === 'running' || e.status === 'pending')
      .forEach((execItem) => {
        const ws = new WebSocket(
          `${process.env.NEXT_PUBLIC_API_URL?.replace('http', 'ws') || 'ws://localhost:8000'}/ws/executions/${execItem.id}`
        );
        ws.onmessage = (event) => {
          try {
            const data = JSON.parse(event.data);
            if (data.type === 'execution_update') {
              setExecutions((prev) =>
                prev.map((e) =>
                  e.id === data.execution_id
                    ? { ...e, status: data.status as ExecutionListItem['status'] }
                    : e
                )
              );
            }
          } catch {
            // ignore non-JSON messages
          }
        };
        sockets.push(ws);
      });
    return () => {
      sockets.forEach((ws) => ws.close());
    };
  }, [executions]);


  return (
    <ProtectedRoute requiredRoles={[UserRole.ADMIN, UserRole.DEVELOPER, UserRole.VIEWER]}>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div><h1 className="text-2xl font-bold">Executions</h1><p className="text-muted-foreground mt-1">Monitor workflow executions</p></div>
          <Button variant="outline" onClick={fetchExecutions} disabled={loading}><RefreshCw className={`h-4 w-4 mr-2 ${loading ? 'animate-spin' : ''}`} />Refresh</Button>
        </div>
        {error && <div className="rounded-md border border-red-200 bg-red-50 p-4 text-red-700">{error}</div>}
        {executions.length === 0 && !loading ? (
          <div className="text-center py-12 border rounded-lg"><Clock className="h-12 w-12 mx-auto text-muted-foreground mb-4" /><h3 className="text-lg font-medium">No executions yet</h3></div>
        ) : (
          <div className="space-y-3">
            {executions.map((e) => (
              <div key={e.id} className="border rounded-lg p-4 bg-card flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <StatusIcon status={e.status} />
                  <div>
                    <div className="font-mono text-sm">{e.id.slice(0, 8)}</div>
                    <div className="text-xs text-muted-foreground">Steps: {e.completed_steps}/{e.step_count}</div>
                  </div>
                </div>
                <div className="flex gap-2">
                  <Button size="sm" variant="outline" onClick={() => runExecution(e.id)} disabled={e.status !== 'pending'}><Play className="h-4 w-4" /></Button>
                  <Button size="sm" variant="outline" onClick={() => cancelExecution(e.id)} disabled={e.status !== 'running'}><Square className="h-4 w-4" /></Button>
                  <Button size="sm" variant="outline" onClick={() => router.push(`/executions/${e.id}`)}><Eye className="h-4 w-4" /></Button>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Execution Details Modal */}
      <Dialog open={!!selectedExecution} onOpenChange={(open) => !open && setSelectedExecution(null)}>
        <DialogContent className="max-w-2xl max-h-[80vh] overflow-y-auto">
          <DialogHeader>
            <DialogTitle>Execution Details</DialogTitle>
            <DialogDescription>
              Workflow: {selectedExecution?.workflow_id}
              <span className="ml-2 inline-flex items-center rounded-full border px-2 py-0.5 text-xs font-semibold">
                {selectedExecution?.status}
              </span>
            </DialogDescription>
          </DialogHeader>

          {selectedExecution && (
            <div className="space-y-4 mt-4">
              {/* Execution Info */}
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="text-muted-foreground">Started</p>
                  <p>{selectedExecution.started_at ? new Date(selectedExecution.started_at).toLocaleString() : 'N/A'}</p>
                </div>
                <div>
                  <p className="text-muted-foreground">Completed</p>
                  <p>{selectedExecution.completed_at ? new Date(selectedExecution.completed_at).toLocaleString() : 'N/A'}</p>
                </div>
                {selectedExecution.error_message && (
                  <div className="col-span-2">
                    <p className="text-muted-foreground">Error</p>
                    <p className="text-red-600">{selectedExecution.error_message}</p>
                  </div>
                )}
              </div>

              {/* Steps */}
              <div className="border rounded-lg">
                <div className="bg-muted/50 px-4 py-2 border-b">
                  <h4 className="font-medium text-sm">Steps ({selectedExecution.steps.length})</h4>
                </div>
                <div className="divide-y">
                  {selectedExecution.steps.map((step: ExecutionStep) => (
                    <div key={step.id} className="px-4 py-3 flex items-start gap-3">
                      <div className="mt-0.5">
                        {step.status === 'running' && <Loader2 className="h-4 w-4 animate-spin text-blue-500" />}
                        {step.status === 'completed' && <CheckCircle className="h-4 w-4 text-green-500" />}
                        {step.status === 'failed' && <XCircle className="h-4 w-4 text-red-500" />}
                        {step.status === 'pending' && <Clock className="h-4 w-4 text-gray-400" />}
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2">
                          <span className="font-medium text-sm capitalize">{step.node_type}</span>
                          <span className="text-xs text-muted-foreground">({step.node_id})</span>
                        </div>
                        {step.error_message && (
                          <p className="text-xs text-red-600 mt-1">{step.error_message}</p>
                        )}
                        {Object.keys(step.output_data).length > 0 && (
                          <div className="mt-2 text-xs bg-muted rounded p-2 font-mono overflow-x-auto">
                            <div className="flex items-center gap-1 text-muted-foreground mb-1">
                              <Terminal className="h-3 w-3" />
                              Output
                            </div>
                            {JSON.stringify(step.output_data, null, 2)}
                          </div>
                        )}
                        {step.screenshot_url && (
                          <div className="mt-2 space-y-1">
                            <div className="flex items-center gap-2">
                              <Camera className="h-3 w-3 text-muted-foreground" />
                              <span className="text-xs text-muted-foreground">Screenshot</span>
                              <button
                                onClick={() => setScreenshotFullscreen(step.screenshot_url || null)}
                                className="text-xs text-blue-500 hover:text-blue-700 flex items-center gap-1"
                              >
                                <Maximize2 className="h-3 w-3" /> Fullscreen
                              </button>
                            </div>
                            <div className="border rounded overflow-hidden bg-muted/30">
                              <img
                                src={step.screenshot_url}
                                alt={`Step: ${step.node_type}`}
                                className="w-full h-auto max-h-40 object-cover cursor-pointer hover:opacity-80 transition-opacity"
                                onClick={() => setScreenshotFullscreen(step.screenshot_url || null)}
                              />
                            </div>
                          </div>
                        )}
                      </div>
                      <ChevronRight className="h-4 w-4 text-muted-foreground shrink-0 mt-0.5" />
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}
        </DialogContent>
      </Dialog>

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
