'use client';

import { useState, useRef, useEffect } from 'react';
import { useRouter } from 'next/navigation';
import { ProtectedRoute } from '@/components/auth';
import { UserRole } from '@/features/auth/types/auth.types';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import {
  Bot,
  Send,
  Sparkles,
  Loader2,
  Wand2,
  MessageSquare,
  ArrowRight,
} from 'lucide-react';
import {
  generateWorkflow,
  chatWithAgent,
  type ChatMessage,
} from '@/lib/api/ai-agents';
import { createWorkflow } from '@/lib/api/workflows';

type Tab = 'generate' | 'chat';

export default function AIAgentPage() {
  const router = useRouter();
  const [tab, setTab] = useState<Tab>('generate');

  // Generate state
  const [prompt, setPrompt] = useState('');
  const [targetUrl, setTargetUrl] = useState('');
  const [generating, setGenerating] = useState(false);
  const [genError, setGenError] = useState<string | null>(null);

  // Chat state
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState('');
  const [chatLoading, setChatLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleGenerate = async () => {
    if (!prompt.trim()) return;
    setGenerating(true);
    setGenError(null);
    try {
      const result = await generateWorkflow(prompt, targetUrl || undefined);
      // Save the generated workflow
      const created = await createWorkflow({
        name: result.name,
        description: result.description,
        nodes: result.nodes,
        edges: result.edges,
      });
      router.push(`/workflows/builder?id=${created.id}`);
    } catch (err) {
      setGenError(err instanceof Error ? err.message : 'Failed to generate');
    } finally {
      setGenerating(false);
    }
  };

  const handleSend = async () => {
    if (!input.trim() || chatLoading) return;
    const userMsg: ChatMessage = { role: 'user', content: input };
    const newMessages = [...messages, userMsg];
    setMessages(newMessages);
    setInput('');
    setChatLoading(true);
    try {
      const response = await chatWithAgent(newMessages);
      setMessages([...newMessages, { role: 'assistant', content: response.message }]);
    } catch (err) {
      setMessages([
        ...newMessages,
        { role: 'assistant', content: `Error: ${err instanceof Error ? err.message : 'failed'}` },
      ]);
    } finally {
      setChatLoading(false);
    }
  };

  const examplePrompts = [
    'Login to a website and download the latest invoice PDF',
    'Scrape product prices from an e-commerce site',
    'Fill a contact form with sample data and submit',
    'Extract data from a table and save to spreadsheet',
  ];

  return (
    <ProtectedRoute requiredRoles={[UserRole.ADMIN, UserRole.DEVELOPER]}>
      <div className="space-y-6 max-w-5xl mx-auto">
        <div className="flex items-center gap-3">
          <div className="h-12 w-12 rounded-xl bg-gradient-to-br from-purple-500 to-indigo-600 flex items-center justify-center shadow-lg">
            <Bot className="h-6 w-6 text-white" />
          </div>
          <div>
            <h1 className="text-2xl font-bold">AI Agent</h1>
            <p className="text-muted-foreground">
              Generate workflows with natural language or chat with the AI assistant
            </p>
          </div>
        </div>

        {/* Tabs */}
        <div className="flex gap-2 border-b">
          <button
            className={`px-4 py-2 font-medium border-b-2 transition-colors ${
              tab === 'generate'
                ? 'border-primary text-primary'
                : 'border-transparent text-muted-foreground hover:text-foreground'
            }`}
            onClick={() => setTab('generate')}
          >
            <Wand2 className="h-4 w-4 inline mr-2" />
            Generate Workflow
          </button>
          <button
            className={`px-4 py-2 font-medium border-b-2 transition-colors ${
              tab === 'chat'
                ? 'border-primary text-primary'
                : 'border-transparent text-muted-foreground hover:text-foreground'
            }`}
            onClick={() => setTab('chat')}
          >
            <MessageSquare className="h-4 w-4 inline mr-2" />
            Chat
          </button>
        </div>

        {/* Generate Tab */}
        {tab === 'generate' && (
          <div className="space-y-4">
            <div className="bg-card border rounded-lg p-6 space-y-4">
              <div>
                <label className="text-sm font-medium mb-2 block">
                  Describe your automation
                </label>
                <textarea
                  className="w-full min-h-[120px] rounded-md border bg-background px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary"
                  placeholder="e.g., Login to GitHub, navigate to my repositories, and extract a list of stars..."
                  value={prompt}
                  onChange={(e) => setPrompt(e.target.value)}
                  disabled={generating}
                />
              </div>
              <div>
                <label className="text-sm font-medium mb-2 block">
                  Target URL (optional)
                </label>
                <Input
                  placeholder="https://example.com"
                  value={targetUrl}
                  onChange={(e) => setTargetUrl(e.target.value)}
                  disabled={generating}
                />
              </div>
              {genError && (
                <div className="rounded-md border border-red-200 bg-red-50 p-3 text-red-700 text-sm">
                  {genError}
                </div>
              )}
              <Button onClick={handleGenerate} disabled={generating || !prompt.trim()}>
                {generating ? (
                  <>
                    <Loader2 className="h-4 w-4 mr-2 animate-spin" />
                    Generating...
                  </>
                ) : (
                  <>
                    <Sparkles className="h-4 w-4 mr-2" />
                    Generate Workflow
                  </>
                )}
              </Button>
            </div>

            <div>
              <h3 className="text-sm font-medium text-muted-foreground mb-3">
                Example prompts
              </h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                {examplePrompts.map((ex) => (
                  <button
                    key={ex}
                    className="text-left p-3 rounded-md border bg-card hover:bg-accent text-sm group"
                    onClick={() => setPrompt(ex)}
                    disabled={generating}
                  >
                    <span className="flex items-center justify-between">
                      <span>{ex}</span>
                      <ArrowRight className="h-4 w-4 opacity-0 group-hover:opacity-100 transition-opacity" />
                    </span>
                  </button>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* Chat Tab */}
        {tab === 'chat' && (
          <div className="bg-card border rounded-lg flex flex-col h-[600px]">
            <div className="flex-1 overflow-y-auto p-4 space-y-4">
              {messages.length === 0 ? (
                <div className="flex flex-col items-center justify-center h-full text-center">
                  <Bot className="h-12 w-12 text-muted-foreground mb-3" />
                  <p className="text-muted-foreground">
                    Ask anything about workflow automation
                  </p>
                </div>
              ) : (
                messages.map((msg, i) => (
                  <div
                    key={i}
                    className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
                  >
                    <div
                      className={`max-w-[80%] rounded-lg px-4 py-2 ${
                        msg.role === 'user'
                          ? 'bg-primary text-primary-foreground'
                          : 'bg-muted'
                      }`}
                    >
                      <p className="text-sm whitespace-pre-wrap">{msg.content}</p>
                    </div>
                  </div>
                ))
              )}
              {chatLoading && (
                <div className="flex justify-start">
                  <div className="bg-muted rounded-lg px-4 py-2">
                    <Loader2 className="h-4 w-4 animate-spin" />
                  </div>
                </div>
              )}
              <div ref={messagesEndRef} />
            </div>
            <div className="border-t p-4 flex gap-2">
              <Input
                placeholder="Type your message..."
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && !e.shiftKey && handleSend()}
                disabled={chatLoading}
              />
              <Button onClick={handleSend} disabled={chatLoading || !input.trim()}>
                <Send className="h-4 w-4" />
              </Button>
            </div>
          </div>
        )}
      </div>
    </ProtectedRoute>
  );
}
