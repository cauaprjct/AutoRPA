'use client';

/**
 * Documents Page
 *
 * Document management. Backend endpoint not implemented yet — UI scaffold ready.
 */

import { useState } from 'react';
import { ProtectedRoute } from '@/components/auth';
import { Card, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { FileText, Upload, Search, FileSpreadsheet, FileImage, File } from 'lucide-react';
import { Input } from '@/components/ui/input';

interface DocumentItem {
  id: string;
  name: string;
  type: 'pdf' | 'image' | 'spreadsheet' | 'other';
  size: string;
  uploadedAt: string;
}

const ICONS: Record<DocumentItem['type'], React.ComponentType<{ className?: string }>> = {
  pdf: FileText,
  image: FileImage,
  spreadsheet: FileSpreadsheet,
  other: File,
};

export default function DocumentsPage() {
  const [search, setSearch] = useState('');
  // Empty state — connect to /documents endpoint when backend implements it.
  const [documents] = useState<DocumentItem[]>([]);

  const filtered = documents.filter((d) =>
    d.name.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <ProtectedRoute>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold">Documents</h1>
            <p className="text-muted-foreground mt-1">
              Manage files used by your automation workflows
            </p>
          </div>
          <Button disabled>
            <Upload className="h-4 w-4 mr-2" />
            Upload (coming soon)
          </Button>
        </div>

        <div className="relative max-w-md">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder="Search documents..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="pl-9"
          />
        </div>

        {filtered.length === 0 ? (
          <Card>
            <CardContent className="flex flex-col items-center justify-center py-16">
              <FileText className="h-12 w-12 text-muted-foreground mb-4" />
              <p className="text-muted-foreground text-lg mb-2">No documents yet</p>
              <p className="text-muted-foreground text-sm text-center max-w-md">
                Document storage will let you attach PDFs, spreadsheets and images to your
                workflows. The backend endpoint is on the roadmap.
              </p>
            </CardContent>
          </Card>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {filtered.map((doc) => {
              const Icon = ICONS[doc.type];
              return (
                <Card key={doc.id} className="hover:shadow-lg transition-shadow">
                  <CardContent className="p-5 flex items-start gap-3">
                    <div className="h-10 w-10 rounded-lg bg-blue-500/10 flex items-center justify-center shrink-0">
                      <Icon className="h-5 w-5 text-blue-600" />
                    </div>
                    <div className="min-w-0 flex-1">
                      <p className="font-medium truncate">{doc.name}</p>
                      <p className="text-xs text-muted-foreground">
                        {doc.size} ·{' '}
                        {new Date(doc.uploadedAt).toLocaleDateString()}
                      </p>
                    </div>
                  </CardContent>
                </Card>
              );
            })}
          </div>
        )}
      </div>
    </ProtectedRoute>
  );
}
