'use client';

import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';

type AuditEntry = {
  id: string;
  action: string;
  source_paragraph?: string;
  extracted_value?: string;
  previous_value?: string;
  new_value?: string;
  model_used?: string;
  validation_result?: string;
  created_at?: string;
  user_id?: string;
};

type Props = {
  entityType: string;
  entityId: string;
  onClose: () => void;
};

export function AuditTrailModal({ entityType, entityId, onClose }: Props) {
  const { data } = useQuery({
    queryKey: ['audit', entityType, entityId],
    queryFn: () => api.get<{ entries: AuditEntry[] }>(`/clauses/${entityId}/audit-trail`),
    enabled: !!entityId,
  });
  const entries = data?.entries ?? [];

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50" onClick={onClose}>
      <div
        className="bg-white rounded-xl shadow-xl max-w-2xl w-full max-h-[80vh] overflow-hidden flex flex-col"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="p-4 border-b border-slate-200 flex items-center justify-between">
          <h3 className="text-lg font-semibold text-slate-900">Audit trail</h3>
          <button
            type="button"
            onClick={onClose}
            className="text-slate-500 hover:text-slate-700 text-2xl leading-none"
          >
            ×
          </button>
        </div>
        <div className="p-4 overflow-auto flex-1 space-y-4">
          {entries.length === 0 ? (
            <p className="text-slate-500 text-sm">No audit entries yet.</p>
          ) : (
            entries.map((entry) => (
              <div key={entry.id} className="border border-slate-200 rounded-lg p-3 text-sm">
                <div className="font-medium text-slate-700">{entry.action}</div>
                {entry.model_used && (
                  <div className="text-slate-500 mt-0.5">Model: {entry.model_used}</div>
                )}
                {entry.source_paragraph && (
                  <div className="mt-2">
                    <span className="text-slate-500">Source: </span>
                    <p className="text-slate-700 mt-0.5 bg-slate-50 p-2 rounded">{entry.source_paragraph}</p>
                  </div>
                )}
                {(entry.previous_value != null || entry.new_value != null) && (
                  <div className="mt-2 grid grid-cols-2 gap-2">
                    <div>
                      <span className="text-slate-500">Before: </span>
                      <p className="text-slate-700 bg-amber-50 p-1.5 rounded text-xs">{entry.previous_value ?? '—'}</p>
                    </div>
                    <div>
                      <span className="text-slate-500">After: </span>
                      <p className="text-slate-700 bg-emerald-50 p-1.5 rounded text-xs">{entry.new_value ?? '—'}</p>
                    </div>
                  </div>
                )}
                {entry.created_at && (
                  <div className="text-slate-400 text-xs mt-2">{new Date(entry.created_at).toLocaleString()}</div>
                )}
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
