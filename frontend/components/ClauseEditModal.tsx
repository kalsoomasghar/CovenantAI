'use client';

import { useState } from 'react';
import { api } from '@/lib/api';
import { useQueryClient } from '@tanstack/react-query';
import toast from 'react-hot-toast';

type Props = {
  clauseId: string;
  documentId: string;
  clauseType: string;
  currentValue: string;
  onClose: () => void;
};

export function ClauseEditModal({ clauseId, documentId, clauseType, currentValue, onClose }: Props) {
  const [value, setValue] = useState(currentValue);
  const [saving, setSaving] = useState(false);
  const queryClient = useQueryClient();

  async function handleSave() {
    setSaving(true);
    try {
      await api.patch(`/clauses/${clauseId}`, { edited_value: value });
      queryClient.invalidateQueries({ queryKey: ['structured', documentId] });
      queryClient.invalidateQueries({ queryKey: ['document', documentId] });
      toast.success('Saved');
      onClose();
    } catch (e) {
      toast.error(e instanceof Error ? e.message : 'Save failed');
    } finally {
      setSaving(false);
    }
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50" onClick={onClose}>
      <div
        className="bg-white rounded-xl shadow-xl max-w-lg w-full overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="p-4 border-b border-slate-200 flex items-center justify-between">
          <h3 className="text-lg font-semibold text-slate-900">Edit clause — {clauseType}</h3>
          <button type="button" onClick={onClose} className="text-slate-500 hover:text-slate-700 text-2xl leading-none">
            ×
          </button>
        </div>
        <div className="p-4">
          <label className="block text-sm font-medium text-slate-700 mb-1">Extracted value</label>
          <textarea
            value={value}
            onChange={(e) => setValue(e.target.value)}
            rows={4}
            className="w-full px-3 py-2 rounded-lg border border-slate-300 focus:ring-2 focus:ring-sky-500 text-sm"
          />
        </div>
        <div className="p-4 border-t border-slate-200 flex justify-end gap-2">
          <button type="button" onClick={onClose} className="px-4 py-2 rounded-lg border border-slate-300 text-sm font-medium text-slate-700 hover:bg-slate-50">
            Cancel
          </button>
          <button type="button" onClick={handleSave} disabled={saving} className="px-4 py-2 rounded-lg bg-sky-600 text-white text-sm font-medium hover:bg-sky-700 disabled:opacity-50">
            {saving ? 'Saving…' : 'Save'}
          </button>
        </div>
      </div>
    </div>
  );
}
