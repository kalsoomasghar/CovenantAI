import { clsx } from 'clsx';

const statusClass: Record<string, string> = {
  uploaded: 'status-uploaded',
  processing: 'status-processing',
  completed: 'status-completed',
  needs_review: 'status-needs_review',
  failed: 'status-failed',
};

export function StatusBadge({ status }: { status: string }) {
  return (
    <span
      className={clsx(
        'inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium',
        statusClass[status] ?? 'bg-slate-100 text-slate-700'
      )}
    >
      {status.replace('_', ' ')}
    </span>
  );
}
