'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/contexts/AuthContext';
import { useQuery } from '@tanstack/react-query';
import { Layout } from '@/components/Layout';
import { StatusBadge } from '@/components/StatusBadge';
import { api, type DocumentItem } from '@/lib/api';
import { FileUp, FileText } from 'lucide-react';
import toast from 'react-hot-toast';
import { UploadZone } from '@/components/UploadZone';

export default function DashboardPage() {
  const { user, token, isLoading } = useAuth();
  const router = useRouter();
  const [uploading, setUploading] = useState(false);

  useEffect(() => {
    if (!isLoading && !token) router.push('/login');
  }, [token, isLoading, router]);

  const { data: documents = [], refetch } = useQuery({
    queryKey: ['documents'],
    queryFn: () => api.get<DocumentItem[]>('/documents'),
    enabled: !!token,
  });

  async function onUpload(files: File[], entityName?: string) {
    if (!files.length) return;
    setUploading(true);
    try {
      for (const file of files) {
        await api.upload('/documents/upload', file, entityName);
      }
      toast.success('Upload complete. Processing…');
      refetch();
    } catch (err: unknown) {
      toast.error(err instanceof Error ? err.message : 'Upload failed');
    } finally {
      setUploading(false);
    }
  }

  if (isLoading) {
    return (
      <Layout>
        <div className="flex items-center justify-center py-24 text-slate-500">Loading…</div>
      </Layout>
    );
  }
  if (!token) return null;

  return (
    <Layout>
      <div className="mb-8">
        <h1 className="text-2xl font-semibold text-slate-900">Documents</h1>
        <p className="text-slate-600 mt-1">Upload credit agreements and SME financial statements for extraction.</p>
      </div>

      <UploadZone onUpload={onUpload} uploading={uploading} />

      <div className="mt-10">
        <h2 className="text-lg font-medium text-slate-800 mb-4">Recent documents</h2>
        {documents.length === 0 ? (
          <div className="bg-white rounded-xl border border-slate-200 p-12 text-center text-slate-500">
            <FileText className="mx-auto h-12 w-12 text-slate-300 mb-3" />
            <p>No documents yet. Drag and drop a PDF above to get started.</p>
          </div>
        ) : (
          <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
            <table className="min-w-full divide-y divide-slate-200">
              <thead className="bg-slate-50">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase">Name</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase">Entity</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase">Status</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase">Pages</th>
                  <th className="px-6 py-3 text-left text-xs font-medium text-slate-500 uppercase">Uploaded</th>
                  <th className="px-6 py-3 text-right text-xs font-medium text-slate-500 uppercase">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200">
                {documents.map((doc) => (
                  <tr key={doc.id} className="hover:bg-slate-50">
                    <td className="px-6 py-4 text-sm font-medium text-slate-900">{doc.filename}</td>
                    <td className="px-6 py-4 text-sm text-slate-600">{doc.entity_name || '—'}</td>
                    <td className="px-6 py-4"><StatusBadge status={doc.status} /></td>
                    <td className="px-6 py-4 text-sm text-slate-600">{doc.page_count ?? '—'}</td>
                    <td className="px-6 py-4 text-sm text-slate-600">
                      {doc.created_at ? new Date(doc.created_at).toLocaleDateString() : '—'}
                    </td>
                    <td className="px-6 py-4 text-right">
                      <a
                        href={`/dashboard/${doc.id}`}
                        className="text-sky-600 hover:underline text-sm font-medium"
                      >
                        Open
                      </a>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </Layout>
  );
}
