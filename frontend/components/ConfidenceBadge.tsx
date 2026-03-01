import { clsx } from 'clsx';

export function ConfidenceBadge({ score }: { score: number }) {
  const level = score >= 85 ? 'high' : score >= 70 ? 'amber' : 'low';
  return (
    <span
      className={clsx(
        'inline-flex items-center px-2 py-0.5 rounded text-xs font-medium',
        level === 'high' && 'confidence-high',
        level === 'amber' && 'confidence-amber',
        level === 'low' && 'confidence-low'
      )}
    >
      {score}%
    </span>
  );
}
