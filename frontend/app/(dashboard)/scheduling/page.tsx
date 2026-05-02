'use client';

/**
 * Scheduling Page
 *
 * Manage scheduled workflow executions with cron expressions.
 */

import { useState, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { ProtectedRoute } from '@/components/auth';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent } from '@/components/ui/card';
import {
  Plus,
  Calendar,
  Clock,
  Play,
  Pause,
  Trash2,
  Edit,
  Check,
  X,
} from 'lucide-react';
import {
  listScheduledJobs,
  createScheduledJob,
  updateScheduledJob,
  deleteScheduledJob,
  describeCron,
  CRON_PRESETS,
  type ScheduledJob,
  type CreateScheduledJobRequest,
} from '@/lib/api/scheduling';
import { listWorkflows, type Workflow } from '@/lib/api/workflows';
import { toast } from 'sonner';

export default function SchedulingPage() {
  const router = useRouter();
  const [jobs, setJobs] = useState<ScheduledJob[]>([]);
  const [workflows, setWorkflows] = useState<Workflow[]>([]);
  const [loading, setLoading] = useState(true);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [editingJob, setEditingJob] = useState<ScheduledJob | null>(null);

  // Form state
  const [formData, setFormData] = useState<CreateScheduledJobRequest>({
    workflow_id: '',
    name: '',
    description: '',
    trigger_type: 'cron',
    cron_expression: '0 9 * * *',
    interval_minutes: undefined,
    max_executions: undefined,
  });

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const [jobsRes, workflowsRes] = await Promise.all([
        listScheduledJobs(),
        listWorkflows(),
      ]);
      setJobs(jobsRes.items);
      setWorkflows(workflowsRes.items);
    } catch (err) {
      toast.error('Failed to load scheduled jobs');
    } finally {
      setLoading(false);
    }
  };

  const handleCreate = async () => {
    try {
      await createScheduledJob(formData);
      toast.success('Scheduled job created');
      setShowCreateModal(false);
      resetForm();
      loadData();
    } catch (err) {
      toast.error('Failed to create scheduled job');
    }
  };

  const handleUpdate = async () => {
    if (!editingJob) return;
    try {
      await updateScheduledJob(editingJob.id, {
        name: formData.name,
        description: formData.description,
        cron_expression: formData.cron_expression,
        interval_minutes: formData.interval_minutes,
        max_executions: formData.max_executions,
      });
      toast.success('Scheduled job updated');
      setEditingJob(null);
      resetForm();
      loadData();
    } catch (err) {
      toast.error('Failed to update scheduled job');
    }
  };

  const handleDelete = async (id: string) => {
    if (!confirm('Are you sure you want to delete this scheduled job?')) return;
    try {
      await deleteScheduledJob(id);
      toast.success('Scheduled job deleted');
      loadData();
    } catch (err) {
      toast.error('Failed to delete scheduled job');
    }
  };

  const handleToggleStatus = async (job: ScheduledJob) => {
    const newStatus = job.status === 'active' ? 'paused' : 'active';
    try {
      await updateScheduledJob(job.id, { status: newStatus });
      toast.success(`Job ${newStatus === 'active' ? 'resumed' : 'paused'}`);
      loadData();
    } catch (err) {
      toast.error('Failed to update job status');
    }
  };

  const resetForm = () => {
    setFormData({
      workflow_id: '',
      name: '',
      description: '',
      trigger_type: 'cron',
      cron_expression: '0 9 * * *',
      interval_minutes: undefined,
      max_executions: undefined,
    });
  };

  const startEdit = (job: ScheduledJob) => {
    setEditingJob(job);
    setFormData({
      workflow_id: job.workflow_id,
      name: job.name,
      description: job.description,
      trigger_type: job.trigger_type,
      cron_expression: job.cron_expression,
      interval_minutes: job.interval_minutes,
      max_executions: job.max_executions,
    });
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'active':
        return 'bg-green-500';
      case 'paused':
        return 'bg-yellow-500';
      case 'disabled':
      case 'completed':
        return 'bg-gray-400';
      default:
        return 'bg-gray-400';
    }
  };

  if (loading) {
    return (
      <ProtectedRoute>
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary" />
        </div>
      </ProtectedRoute>
    );
  }

  return (
    <ProtectedRoute>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold">Scheduling</h1>
            <p className="text-muted-foreground mt-1">
              Schedule workflows to run automatically with cron expressions
            </p>
          </div>
          <Button onClick={() => setShowCreateModal(true)}>
            <Plus className="h-4 w-4 mr-2" />
            New Schedule
          </Button>
        </div>

        {jobs.length === 0 ? (
          <Card>
            <CardContent className="flex flex-col items-center justify-center py-16">
              <Calendar className="h-12 w-12 text-muted-foreground mb-4" />
              <p className="text-muted-foreground text-lg mb-2">No scheduled jobs yet</p>
              <p className="text-muted-foreground text-sm text-center max-w-md mb-4">
                Create scheduled jobs to run your workflows automatically at specific times
                using cron expressions.
              </p>
              <Button onClick={() => setShowCreateModal(true)}>
                <Plus className="h-4 w-4 mr-2" />
                Create your first schedule
              </Button>
            </CardContent>
          </Card>
        ) : (
          <div className="space-y-3">
            {jobs.map((job) => (
              <Card key={job.id} className="hover:shadow-md transition-shadow">
                <CardContent className="p-4 flex items-center gap-4">
                  <div className={`h-3 w-3 rounded-full ${getStatusColor(job.status)}`} />
                  
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <h3 className="font-semibold">{job.name}</h3>
                      <span className="text-xs px-2 py-0.5 rounded-full bg-muted text-muted-foreground capitalize">
                        {job.status}
                      </span>
                    </div>
                    <p className="text-sm text-muted-foreground truncate">
                      {job.description || 'No description'}
                    </p>
                    <div className="flex items-center gap-4 mt-1 text-xs text-muted-foreground">
                      <span className="flex items-center gap-1">
                        <Clock className="h-3 w-3" />
                        {describeCron(job.cron_expression)}
                      </span>
                      {job.execution_count > 0 && (
                        <span>
                          Ran {job.execution_count} times
                          {job.max_executions && ` / ${job.max_executions}`}
                        </span>
                      )}
                    </div>
                  </div>

                  <div className="flex items-center gap-2">
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={() => handleToggleStatus(job)}
                      title={job.status === 'active' ? 'Pause' : 'Resume'}
                    >
                      {job.status === 'active' ? (
                        <Pause className="h-4 w-4" />
                      ) : (
                        <Play className="h-4 w-4" />
                      )}
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={() => startEdit(job)}
                      title="Edit"
                    >
                      <Edit className="h-4 w-4" />
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="text-destructive hover:text-destructive"
                      onClick={() => handleDelete(job.id)}
                      title="Delete"
                    >
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}

        {/* Create/Edit Modal */}
        {(showCreateModal || editingJob) && (
          <div className="fixed inset-0 bg-black/50 flex items-center justify-center z-50">
            <Card className="w-full max-w-lg max-h-[90vh] overflow-y-auto">
              <CardContent className="p-6 space-y-4">
                <h2 className="text-xl font-bold">
                  {editingJob ? 'Edit Schedule' : 'New Schedule'}
                </h2>

                <div className="space-y-2">
                  <label className="text-sm font-medium">Name</label>
                  <Input
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    placeholder="Daily Report Generation"
                  />
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium">Description</label>
                  <Input
                    value={formData.description}
                    onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                    placeholder="Optional description"
                  />
                </div>

                {!editingJob && (
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Workflow</label>
                    <select
                      className="w-full h-10 rounded-md border bg-background px-3"
                      value={formData.workflow_id}
                      onChange={(e) => setFormData({ ...formData, workflow_id: e.target.value })}
                    >
                      <option value="">Select a workflow</option>
                      {workflows.map((wf) => (
                        <option key={wf.id} value={wf.id}>
                          {wf.name}
                        </option>
                      ))}
                    </select>
                  </div>
                )}

                <div className="space-y-2">
                  <label className="text-sm font-medium">Schedule</label>
                  <select
                    className="w-full h-10 rounded-md border bg-background px-3"
                    value={formData.cron_expression}
                    onChange={(e) => setFormData({ ...formData, cron_expression: e.target.value })}
                  >
                    {CRON_PRESETS.map((preset) => (
                      <option key={preset.value} value={preset.value}>
                        {preset.label}
                      </option>
                    ))}
                  </select>
                  <p className="text-xs text-muted-foreground">
                    Cron: {formData.cron_expression}
                  </p>
                </div>

                <div className="space-y-2">
                  <label className="text-sm font-medium">Max Executions (optional)</label>
                  <Input
                    type="number"
                    value={formData.max_executions || ''}
                    onChange={(e) => setFormData({ 
                      ...formData, 
                      max_executions: e.target.value ? parseInt(e.target.value) : undefined 
                    })}
                    placeholder="Leave empty for unlimited"
                  />
                </div>

                <div className="flex justify-end gap-2 pt-4">
                  <Button
                    variant="outline"
                    onClick={() => {
                      setShowCreateModal(false);
                      setEditingJob(null);
                      resetForm();
                    }}
                  >
                    <X className="h-4 w-4 mr-2" />
                    Cancel
                  </Button>
                  <Button
                    onClick={editingJob ? handleUpdate : handleCreate}
                    disabled={!formData.name || (!editingJob && !formData.workflow_id)}
                  >
                    <Check className="h-4 w-4 mr-2" />
                    {editingJob ? 'Update' : 'Create'}
                  </Button>
                </div>
              </CardContent>
            </Card>
          </div>
        )}
      </div>
    </ProtectedRoute>
  );
}
