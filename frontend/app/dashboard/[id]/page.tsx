'use client';

import { useParams, useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import { useQuery } from '@tanstack/react-query';
import { Layout } from '@/components/Layout';
import { PdfViewer } from '@/components/PdfViewer';
import { StatusBadge } from '@/components/StatusBadge';
import { ConfidenceBadge } from '@/components/ConfidenceBadge';
import { api, type DocumentItem, type ExtractedClauseItem, type StructuredData } from '@/lib/api';
import {
  ArrowLeft,
  Download,
  FileJson,
  Eye,
} from 'lucide-react';
import Link from 'next/link';
import toast from 'react-hot-toast';
import { AuditTrailModal } from '@/components/AuditTrailModal';
import { EntityProfileModal } from '@/components/EntityProfileModal';
import { ClauseEditModal } from '@/components/ClauseEditModal';

export default function DocumentDetailPage() {
  const params = useParams();
  const id = params.id as string;
  const router = useRouter();
  const { token, isLoading } = useAuth();
  const [pageNumber, setPageNumber] = useState(1);
  const [highlightPage, setHighlightPage] = useState<number | null>(null);
  const [auditClauseId, setAuditClauseId] = useState<string | null>(null);
  const [showEntityProfile, setShowEntityProfile] = useState(false);
  const [editClause, setEditClause] = useState<{ id: string; type: string; value: string } | null>(null);

  useEffect(() => {
    if (!isLoading && !token) router.push('/login');
  }, [token, isLoading, router]);

  const { data: doc, isLoading: docLoading } = useQuery({
    queryKey: ['document', id],
    queryFn: () => api.get<DocumentItem & { extracted_clauses_count?: number; financial_metrics_count?: number }>(`/documents/${id}`),
    enabled: !!token && !!id,
  });

  const { data: structured, isLoading: structLoading } = useQuery({
    queryKey: ['structured', id],
    queryFn: () => api.get<StructuredData>(`/documents/${id}/structured-data`),
    enabled: !!token && !!id,
  });

  async function downloadExcel() {
    try {
      const blob = await api.getBlob(`/api/export/documents/${id}/excel`);
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = (doc?.filename || 'export').replace('.pdf', '_covenants.xlsx');
      a.click();
      URL.revokeObjectURL(a.href);
      toast.success('Download started');
    } catch (e) {
      toast.error(e instanceof Error ? e.message : 'Download failed');
    }
  }
  async function downloadJson() {
    try {
      const data = await api.get<StructuredData>(`/documents/${id}/structured-data`);
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = (doc?.filename || 'export').replace('.pdf', '_structured.json');
      a.click();
      URL.revokeObjectURL(a.href);
      toast.success('Download started');
    } catch (e) {
      toast.error(e instanceof Error ? e.message : 'Download failed');
    }
  }

  if (!token) return null;
  if (docLoading || !doc) {
    return (
      <Layout>
        <div className="flex items-center justify-center py-24 text-slate-500">Loading document…</div>
      </Layout>
    );
  }

  const clauses = structured?.clauses ?? [];
  const metrics = structured?.financial_metrics ?? [];

  return (
    <Layout>
      <div className="mb-6 flex items-center justify-between flex-wrap gap-4">
        <div className="flex items-center gap-4">
          <Link
            href="/dashboard"
            className="flex items-center gap-1 text-slate-600 hover:text-slate-900"
          >
            <ArrowLeft className="h-4 w-4" /> Back
          </Link>
          <div>
            <h1 className="text-xl font-semibold text-slate-900">{doc.filename}</h1>
            <div className="flex items-center gap-3 mt-1">
              <StatusBadge status={doc.status} />
              {doc.entity_name && (
                <span className="text-sm text-slate-600">{doc.entity_name}</span>
              )}
              <button
                type="button"
                onClick={() => setShowEntityProfile(true)}
                className="text-sm text-sky-600 hover:underline"
              >
                Entity profile & vLEI
              </button>
            </div>
          </div>
        </div>
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={downloadExcel}
            className="flex items-center gap-1.5 px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            <Download className="h-4 w-4" /> Excel
          </button>
          <button
            type="button"
            onClick={downloadJson}
            className="flex items-center gap-1.5 px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50"
          >
            <FileJson className="h-4 w-4" /> JSON
          </button>
        </div>
      </div>

      {/* Split view */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Left: PDF */}
        <div className="bg-white rounded-xl border border-slate-200 p-4">
          <h2 className="text-sm font-medium text-slate-700 mb-3">Document</h2>
          <PdfViewer
            documentId={id}
            pageNumber={pageNumber}
            onPageChange={setPageNumber}
            highlightPage={highlightPage ?? undefined}
          />
        </div>

        {/* Right: Structured data */}
        <div className="bg-white rounded-xl border border-slate-200 overflow-hidden flex flex-col">
          <h2 className="text-sm font-medium text-slate-700 p-4 border-b border-slate-200">
            Extracted covenants & metrics
          </h2>
          {structLoading ? (
            <div className="p-8 text-slate-500">Loading…</div>
          ) : (
            <div className="overflow-auto flex-1">
              <table className="min-w-full divide-y divide-slate-200">
                <thead className="bg-slate-50">
                  <tr>
                    <th className="px-4 py-2 text-left text-xs font-medium text-slate-500 uppercase">Type</th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-slate-500 uppercase">Value</th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-slate-500 uppercase">Page</th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-slate-500 uppercase">Confidence</th>
                    <th className="px-4 py-2 text-left text-xs font-medium text-slate-500 uppercase">Validation</th>
                    <th className="px-4 py-2 text-right text-xs font-medium text-slate-500 uppercase">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-200">
                  {clauses.map((c: { id: string; clause_type: string; extracted_value: string; page_number: number; confidence_score: number; validation_status?: string }) => (
                    <tr
                      key={c.id}
                      className="hover:bg-sky-50/50 cursor-pointer"
                      onClick={() => {
                        setPageNumber(c.page_number);
                        setHighlightPage(c.page_number);
                        setTimeout(() => setHighlightPage(null), 2000);
                      }}
                    >
                      <td className="px-4 py-2 text-sm font-medium text-slate-900">{c.clause_type}</td>
                      <td className="px-4 py-2 text-sm text-slate-700 max-w-xs truncate" title={c.extracted_value}>
                        {c.extracted_value}
                      </td>
                      <td className="px-4 py-2 text-sm text-slate-600">{c.page_number}</td>
                      <td className="px-4 py-2">
                        <ConfidenceBadge score={c.confidence_score} />
                      </td>
                      <td className="px-4 py-2 text-sm text-slate-600">{c.validation_status ?? '—'}</td>
                      <td className="px-4 py-2 text-right">
                        <div className="flex items-center justify-end gap-2">
                          <button
                            type="button"
                          onClick={(e: React.MouseEvent) => {
                            e.stopPropagation();
                            setEditClause({ id: c.id, type: c.clause_type, value: c.extracted_value });
                          }}
                            className="text-sky-600 hover:underline text-sm"
                          >
                            Edit
                          </button>
                          <button
                            type="button"
                          onClick={(e: React.MouseEvent) => {
                            e.stopPropagation();
                            setAuditClauseId(c.id);
                          }}
                            className="text-sky-600 hover:underline text-sm flex items-center gap-0.5"
                          >
                            <Eye className="h-3.5 w-3.5" /> Audit
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                  {metrics.map((m: { id: string; metric_name: string; extracted_value?: string; numeric_value?: number; unit?: string; validation_passed?: string }) => (
                    <tr key={m.id} className="hover:bg-slate-50">
                      <td className="px-4 py-2 text-sm font-medium text-slate-900">{m.metric_name}</td>
                      <td className="px-4 py-2 text-sm text-slate-700">{m.extracted_value ?? m.numeric_value ?? '—'}</td>
                      <td className="px-4 py-2 text-sm text-slate-600">—</td>
                      <td className="px-4 py-2">—</td>
                      <td className="px-4 py-2 text-sm text-slate-600">{m.validation_passed ?? '—'}</td>
                      <td className="px-4 py-2" />
                    </tr>
                  ))}
                </tbody>
              </table>
              {clauses.length === 0 && metrics.length === 0 && (
                <div className="p-8 text-center text-slate-500 text-sm">
                  No extracted data yet. Processing may still be running.
                </div>
              )}
            </div>
          )}
        </div>
      </div>

      {auditClauseId && (
        <AuditTrailModal
          entityType="clause"
          entityId={auditClauseId}
          onClose={() => setAuditClauseId(null)}
        />
      )}
      {showEntityProfile && (
        <EntityProfileModal documentId={id} onClose={() => setShowEntityProfile(false)} />
      )}
      {editClause && (
        <ClauseEditModal
          clauseId={editClause.id}
          documentId={id}
          clauseType={editClause.type}
          currentValue={editClause.value}
          onClose={() => setEditClause(null)}
        />
      )}
    </Layout>
  );
}
