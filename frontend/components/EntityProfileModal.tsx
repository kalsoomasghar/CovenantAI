'use client';

import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';

type Profile = {
  document_id: string;
  entity_name?: string;
  vlei?: string;
  vlei_verified: boolean;
  note: string;
};

type Props = {
  documentId: string;
  onClose: () => void;
};

export function EntityProfileModal({ documentId, onClose }: Props) {
  const { data: profile } = useQuery({
    queryKey: ['entity-profile', documentId],
    queryFn: () => api.get<Profile>(`/entity-profile/${documentId}`),
    enabled: !!documentId,
  });

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/50" onClick={onClose}>
      <div
        className="bg-white rounded-xl shadow-xl max-w-md w-full overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="p-4 border-b border-slate-200 flex items-center justify-between">
          <h3 className="text-lg font-semibold text-slate-900">Entity profile & vLEI</h3>
          <button type="button" onClick={onClose} className="text-slate-500 hover:text-slate-700 text-2xl leading-none">
            ×
          </button>
        </div>
        <div className="p-4 space-y-4">
          <p className="text-slate-600 text-sm">{profile?.note ?? 'vLEI integration placeholder — architecture ready for identity verification.'}</p>
          <div>
            <label className="block text-sm font-medium text-slate-700 mb-1">Verifiable Legal Entity Identifier (vLEI)</label>
            <input
              type="text"
              placeholder="vLEI placeholder"
              defaultValue={profile?.vlei}
              className="w-full px-3 py-2 rounded-lg border border-slate-300 text-sm"
              readOnly
            />
          </div>
          <div className="flex items-center gap-2 text-sm text-slate-600">
            <span>Verified: {profile?.vlei_verified ? 'Yes' : 'No'}</span>
          </div>
        </div>
      </div>
    </div>
  );
}
