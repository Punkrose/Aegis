import type { Severity } from '../lib/types';

const SEVERITY_CONFIG: Record<Severity, { bg: string; text: string; border: string; glow: string }> = {
  critical: {
    bg: 'bg-red-500/15',
    text: 'text-red-400',
    border: 'border-red-500/30',
    glow: 'shadow-[0_0_10px_rgba(255,51,102,0.3)]',
  },
  high: {
    bg: 'bg-orange-500/15',
    text: 'text-orange-400',
    border: 'border-orange-500/30',
    glow: 'shadow-[0_0_10px_rgba(255,140,0,0.3)]',
  },
  medium: {
    bg: 'bg-yellow-500/15',
    text: 'text-yellow-400',
    border: 'border-yellow-500/30',
    glow: 'shadow-[0_0_10px_rgba(255,215,0,0.2)]',
  },
  low: {
    bg: 'bg-blue-500/15',
    text: 'text-blue-400',
    border: 'border-blue-500/30',
    glow: 'shadow-[0_0_10px_rgba(0,212,255,0.2)]',
  },
  info: {
    bg: 'bg-gray-500/15',
    text: 'text-gray-400',
    border: 'border-gray-500/30',
    glow: '',
  },
};

export default function AlertBadge({ severity, size = 'sm' }: { severity: Severity; size?: 'sm' | 'md' | 'lg' }) {
  const c = SEVERITY_CONFIG[severity];
  const sizeClasses = {
    sm: 'text-[10px] px-2 py-0.5',
    md: 'text-xs px-2.5 py-1',
    lg: 'text-sm px-3 py-1.5',
  };

  return (
    <span
      className={`inline-flex items-center font-mono font-semibold uppercase tracking-wider rounded-md border
        ${c.bg} ${c.text} ${c.border} ${c.glow} ${sizeClasses[size]}`}
    >
      {severity === 'critical' && (
        <span className="w-1.5 h-1.5 rounded-full bg-red-400 mr-1.5 animate-pulse" />
      )}
      {severity}
    </span>
  );
}
