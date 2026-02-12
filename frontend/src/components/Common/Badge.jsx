import { clsx } from 'clsx';

const riskColors = {
  critical: 'badge-critical',
  high: 'badge-high',
  medium: 'badge-medium',
  low: 'badge-low',
};

const statusColors = {
  uploaded: 'bg-blue-100 text-blue-800',
  processing: 'bg-yellow-100 text-yellow-800',
  analyzed: 'bg-green-100 text-green-800',
  failed: 'bg-red-100 text-red-800',
};

export function RiskBadge({ level }) {
  if (!level) return null;
  return (
    <span className={clsx(riskColors[level] || 'badge-low')}>
      {level.charAt(0).toUpperCase() + level.slice(1)}
    </span>
  );
}

export function StatusBadge({ status }) {
  if (!status) return null;
  return (
    <span className={clsx(
      'inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium',
      statusColors[status] || 'bg-gray-100 text-gray-800'
    )}>
      {status.charAt(0).toUpperCase() + status.slice(1)}
    </span>
  );
}

export default function Badge({ children, color = 'gray', className = '' }) {
  const colors = {
    gray: 'bg-gray-100 text-gray-800',
    blue: 'bg-blue-100 text-blue-800',
    green: 'bg-green-100 text-green-800',
    red: 'bg-red-100 text-red-800',
    yellow: 'bg-yellow-100 text-yellow-800',
    purple: 'bg-purple-100 text-purple-800',
  };

  return (
    <span className={clsx(
      'inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium',
      colors[color],
      className,
    )}>
      {children}
    </span>
  );
}
