'use client';

/**
 * Workflow Builder Page
 *
 * Visual workflow builder using React Flow for drag-and-drop automation design.
 * Supports: Start, Click, Type, Extract, Decision, End nodes.
 */

import { useCallback, useState, useEffect } from 'react';
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  addEdge,
  useNodesState,
  useEdgesState,
  Connection,
  Edge,
  Node,
  Panel,
  useReactFlow,
  ReactFlowProvider,
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';

import { ProtectedRoute } from '@/components/auth';
import { UserRole } from '@/features/auth/types/auth.types';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Save, Play, ArrowLeft, Trash2, Plus, X } from 'lucide-react';
import { useRouter, useSearchParams } from 'next/navigation';
import {
  createWorkflow,
  updateWorkflow,
  getWorkflow,
  type Workflow,
} from '@/lib/api/workflows';
import { createExecution, runExecution } from '@/lib/api/executions';
import { toast } from 'sonner';

// Node types
const nodeTypes = {
  start: StartNode,
  click: ActionNode,
  type: ActionNode,
  extract: ActionNode,
  decision: DecisionNode,
  end: EndNode,
};

function StartNode({ data }: { data: { label: string } }) {
  return (
    <div className="px-4 py-2 rounded-lg bg-green-500 text-white font-semibold shadow-lg border-2 border-green-600 cursor-pointer">
      <div className="text-xs opacity-75">Start</div>
      <div className="text-sm">{data.label}</div>
    </div>
  );
}

function EndNode({ data }: { data: { label: string } }) {
  return (
    <div className="px-4 py-2 rounded-lg bg-red-500 text-white font-semibold shadow-lg border-2 border-red-600 cursor-pointer">
      <div className="text-xs opacity-75">End</div>
      <div className="text-sm">{data.label}</div>
    </div>
  );
}

function ActionNode({ data }: { data: { label: string; type: string } }) {
  const colors: Record<string, string> = {
    click: 'bg-blue-500 border-blue-600',
    type: 'bg-purple-500 border-purple-600',
    extract: 'bg-amber-500 border-amber-600',
  };
  const color = colors[data.type] || 'bg-gray-500 border-gray-600';

  return (
    <div className={`px-4 py-2 rounded-lg text-white font-semibold shadow-lg border-2 cursor-pointer ${color}`}>
      <div className="text-xs opacity-75 capitalize">{data.type}</div>
      <div className="text-sm">{data.label}</div>
    </div>
  );
}

function DecisionNode({ data }: { data: { label: string } }) {
  return (
    <div className="px-4 py-3 rounded-lg bg-yellow-500 text-white font-semibold shadow-lg border-2 border-yellow-600 transform rotate-0 cursor-pointer">
      <div className="text-xs opacity-75">Decision</div>
      <div className="text-sm">{data.label}</div>
    </div>
  );
}

const initialNodes: Node[] = [
  {
    id: 'start',
    type: 'start',
    position: { x: 250, y: 50 },
    data: { label: 'Start' },
  },
];

const initialEdges: Edge[] = [];

function WorkflowBuilderInner() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const workflowId = searchParams.get('id');
  const { screenToFlowPosition } = useReactFlow();

  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes);
  const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges);
  const [workflowName, setWorkflowName] = useState('New Workflow');
  const [workflowDescription, setWorkflowDescription] = useState('');
  const [isSaving, setIsSaving] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [isTesting, setIsTesting] = useState(false);
  const [selectedNode, setSelectedNode] = useState<Node | null>(null);

  // Load existing workflow if editing
  useEffect(() => {
    if (workflowId) {
      setIsLoading(true);
      getWorkflow(workflowId)
        .then((workflow: Workflow) => {
          setWorkflowName(workflow.name);
          setWorkflowDescription(workflow.description || '');
          setNodes(
            workflow.nodes.map((n) => ({
              id: n.id,
              type: n.type,
              position: n.position,
              data: n.data,
            }))
          );
          setEdges(
            workflow.edges.map((e) => ({
              id: e.id,
              source: e.source,
              target: e.target,
              sourceHandle: e.sourceHandle,
              targetHandle: e.targetHandle,
            }))
          );
        })
        .catch(console.error)
        .finally(() => setIsLoading(false));
    }
  }, [workflowId, setNodes, setEdges]);

  const onConnect = useCallback(
    (connection: Connection) => setEdges((eds) => addEdge(connection, eds)),
    [setEdges]
  );

  const onNodeClick = useCallback(
    (_event: React.MouseEvent, node: Node) => {
      setSelectedNode(node);
    },
    []
  );

  const updateSelectedNodeData = (key: string, value: string) => {
    if (!selectedNode) return;
    const updated = {
      ...selectedNode,
      data: { ...selectedNode.data, [key]: value },
    };
    setSelectedNode(updated);
    setNodes((nds) =>
      nds.map((n) => (n.id === updated.id ? updated : n))
    );
  };

  const deleteSelectedNode = () => {
    if (!selectedNode) return;
    setNodes((nds) => nds.filter((n) => n.id !== selectedNode.id));
    setEdges((eds) =>
      eds.filter(
        (e) => e.source !== selectedNode.id && e.target !== selectedNode.id
      )
    );
    setSelectedNode(null);
  };

  const addNode = useCallback(
    (type: string) => {
      const id = `${type}-${Date.now()}`;
      const newNode: Node = {
        id,
        type,
        position: screenToFlowPosition({
          x: 250 + Math.random() * 100,
          y: 150 + nodes.length * 80,
        }),
        data: {
          label: type === 'start' ? 'Start' : type === 'end' ? 'End' : `${type} action`,
          type,
        },
      };
      setNodes((nds) => [...nds, newNode]);
    },
    [nodes.length, setNodes, screenToFlowPosition]
  );

  const handleSave = async () => {
    setIsSaving(true);
    try {
      const payload = {
        name: workflowName,
        description: workflowDescription,
        nodes: nodes.map((n) => ({
          id: n.id,
          type: n.type || 'default',
          position: n.position,
          data: n.data,
        })),
        edges: edges.map((e) => ({
          id: e.id,
          source: e.source,
          target: e.target,
          sourceHandle: e.sourceHandle || undefined,
          targetHandle: e.targetHandle || undefined,
        })),
      };

      if (workflowId) {
        await updateWorkflow(workflowId, payload);
      } else {
        await createWorkflow(payload);
      }
      router.push('/workflows');
    } catch (error) {
      console.error('Failed to save workflow:', error);
      alert('Failed to save workflow. Please try again.');
    } finally {
      setIsSaving(false);
    }
  };

  const handleTest = async () => {
    setIsTesting(true);
    try {
      // Save workflow first (needed to have a workflow_id for execution)
      const payload = {
        name: workflowName,
        description: workflowDescription,
        nodes: nodes.map((n) => ({
          id: n.id,
          type: n.type || 'default',
          position: n.position,
          data: n.data,
        })),
        edges: edges.map((e) => ({
          id: e.id,
          source: e.source,
          target: e.target,
          sourceHandle: e.sourceHandle || undefined,
          targetHandle: e.targetHandle || undefined,
        })),
      };

      let currentWorkflowId = workflowId;
      if (!currentWorkflowId) {
        const created = await createWorkflow(payload);
        currentWorkflowId = created.id;
      } else {
        await updateWorkflow(currentWorkflowId, payload);
      }

      // Create and run execution
      const execution = await createExecution(currentWorkflowId);
      await runExecution(execution.id);

      toast.success('Execution started', {
        description: `Execution ${execution.id.slice(0, 8)} started successfully`,
      });

      router.push('/executions');
    } catch (error) {
      console.error('Failed to test workflow:', error);
      toast.error('Failed to start execution', {
        description: error instanceof Error ? error.message : 'Please try again',
      });
    } finally {
      setIsTesting(false);
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary" />
      </div>
    );
  }

  return (
    <div className="h-[calc(100vh-4rem)] flex flex-col">
      {/* Header */}
      <div className="flex items-center justify-between px-6 py-4 border-b bg-background/80 backdrop-blur-sm">
        <div className="flex items-center gap-4">
          <Button
            variant="ghost"
            size="sm"
            onClick={() => router.push('/workflows')}
          >
            <ArrowLeft className="h-4 w-4 mr-2" />
            Back
          </Button>
          <div className="flex flex-col">
            <Input
              value={workflowName}
              onChange={(e) => setWorkflowName(e.target.value)}
              className="h-8 font-semibold text-lg border-none bg-transparent px-0 focus-visible:ring-0"
              placeholder="Workflow name"
            />
            <Input
              value={workflowDescription}
              onChange={(e) => setWorkflowDescription(e.target.value)}
              className="h-6 text-sm text-muted-foreground border-none bg-transparent px-0 focus-visible:ring-0"
              placeholder="Description (optional)"
            />
          </div>
        </div>
        <div className="flex items-center gap-2">
          <Button
            variant="outline"
            size="sm"
            onClick={() => {
              setNodes(initialNodes);
              setEdges([]);
            }}
          >
            <Trash2 className="h-4 w-4 mr-2" />
            Clear
          </Button>
          <Button
            variant="outline"
            size="sm"
            onClick={handleTest}
            disabled={isTesting || isSaving}
          >
            <Play className="h-4 w-4 mr-2" />
            {isTesting ? 'Starting...' : 'Test'}
          </Button>
          <Button
            size="sm"
            onClick={handleSave}
            disabled={isSaving}
          >
            <Save className="h-4 w-4 mr-2" />
            {isSaving ? 'Saving...' : 'Save'}
          </Button>
        </div>
      </div>

      {/* Builder */}
      <div className="flex-1 relative flex">
        <ReactFlow
          nodes={nodes}
          edges={edges}
          onNodesChange={onNodesChange}
          onEdgesChange={onEdgesChange}
          onConnect={onConnect}
          onNodeClick={onNodeClick}
          nodeTypes={nodeTypes}
          fitView
          className="flex-1"
        >
          <Background />
          <Controls />
          <MiniMap />

          {/* Node Palette */}
          <Panel position="top-right" className="m-4">
            <div className="glass-card p-4 rounded-lg space-y-2 min-w-[180px]">
              <h3 className="font-semibold text-sm mb-3">Add Node</h3>
              <Button
                variant="outline"
                size="sm"
                className="w-full justify-start"
                onClick={() => addNode('click')}
              >
                <Plus className="h-3 w-3 mr-2" />
                Click
              </Button>
              <Button
                variant="outline"
                size="sm"
                className="w-full justify-start"
                onClick={() => addNode('type')}
              >
                <Plus className="h-3 w-3 mr-2" />
                Type Text
              </Button>
              <Button
                variant="outline"
                size="sm"
                className="w-full justify-start"
                onClick={() => addNode('extract')}
              >
                <Plus className="h-3 w-3 mr-2" />
                Extract Data
              </Button>
              <Button
                variant="outline"
                size="sm"
                className="w-full justify-start"
                onClick={() => addNode('decision')}
              >
                <Plus className="h-3 w-3 mr-2" />
                Decision
              </Button>
              <Button
                variant="outline"
                size="sm"
                className="w-full justify-start"
                onClick={() => addNode('end')}
              >
                <Plus className="h-3 w-3 mr-2" />
                End
              </Button>
            </div>
          </Panel>
        </ReactFlow>

        {/* Properties Panel */}
        {selectedNode && (
          <div className="w-72 border-l bg-background/95 backdrop-blur-sm flex flex-col">
            <div className="flex items-center justify-between px-4 py-3 border-b">
              <h3 className="font-semibold text-sm">Properties</h3>
              <Button
                variant="ghost"
                size="icon-sm"
                onClick={() => setSelectedNode(null)}
              >
                <X className="h-4 w-4" />
              </Button>
            </div>
            <div className="p-4 space-y-4 overflow-y-auto flex-1">
              <div>
                <label className="text-xs font-medium text-muted-foreground mb-1 block">
                  Node Type
                </label>
                <p className="text-sm capitalize">{selectedNode.type}</p>
              </div>
              <div>
                <label className="text-xs font-medium text-muted-foreground mb-1 block">
                  Label
                </label>
                <Input
                  value={(selectedNode.data.label as string) || ''}
                  onChange={(e) => updateSelectedNodeData('label', e.target.value)}
                  className="h-8"
                />
              </div>
              {selectedNode.type === 'start' && (
                <div>
                  <label className="text-xs font-medium text-muted-foreground mb-1 block">
                    URL
                  </label>
                  <Input
                    value={(selectedNode.data.url as string) || ''}
                    onChange={(e) => updateSelectedNodeData('url', e.target.value)}
                    placeholder="https://example.com"
                    className="h-8"
                  />
                </div>
              )}
              {(selectedNode.type === 'click' || selectedNode.type === 'type' || selectedNode.type === 'extract') && (
                <div>
                  <label className="text-xs font-medium text-muted-foreground mb-1 block">
                    Selector (CSS)
                  </label>
                  <Input
                    value={(selectedNode.data.selector as string) || ''}
                    onChange={(e) => updateSelectedNodeData('selector', e.target.value)}
                    placeholder="#id, .class, tag[name=value]"
                    className="h-8"
                  />
                </div>
              )}
              {selectedNode.type === 'type' && (
                <div>
                  <label className="text-xs font-medium text-muted-foreground mb-1 block">
                    Text to type
                  </label>
                  <Input
                    value={(selectedNode.data.text as string) || ''}
                    onChange={(e) => updateSelectedNodeData('text', e.target.value)}
                    placeholder="Enter text..."
                    className="h-8"
                  />
                </div>
              )}
              {selectedNode.type === 'extract' && (
                <div>
                  <label className="text-xs font-medium text-muted-foreground mb-1 block">
                    Attribute
                  </label>
                  <Input
                    value={(selectedNode.data.attribute as string) || 'textContent'}
                    onChange={(e) => updateSelectedNodeData('attribute', e.target.value)}
                    placeholder="textContent, href, value..."
                    className="h-8"
                  />
                </div>
              )}
              {selectedNode.type === 'decision' && (
                <div>
                  <label className="text-xs font-medium text-muted-foreground mb-1 block">
                    Condition
                  </label>
                  <Input
                    value={(selectedNode.data.condition as string) || ''}
                    onChange={(e) => updateSelectedNodeData('condition', e.target.value)}
                    placeholder="element_exists('#submit')"
                    className="h-8"
                  />
                </div>
              )}
              <div className="pt-2">
                <Button
                  variant="destructive"
                  size="sm"
                  className="w-full"
                  onClick={deleteSelectedNode}
                >
                  <Trash2 className="h-4 w-4 mr-2" />
                  Delete Node
                </Button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

export default function WorkflowBuilderPage() {
  return (
    <ProtectedRoute requiredRoles={[UserRole.ADMIN, UserRole.DEVELOPER]}>
      <ReactFlowProvider>
        <WorkflowBuilderInner />
      </ReactFlowProvider>
    </ProtectedRoute>
  );
}
