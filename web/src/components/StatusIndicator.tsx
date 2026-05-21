type StatusColor = 'green' | 'red' | 'orange' | 'blue' | 'yellow';

export default function StatusIndicator({
  color = 'green',
  size = 'sm',
  label,
}: {
  color?: StatusColor;
  size?: 'xs' | 'sm' | 'md';
  label?: string;
}) {
  const sizeMap = { xs: 'w-2 h-2', sm: 'w-2.5 h-2.5', md: 'w-3 h-3' };
  const colorMap: Record<StatusColor, { bg: string; glow: string }> = {
    green: { bg: 'bg-green-400', glow: 'shadow-[0_0_8px_rgba(74,222,128,0.6)]' },
    red: { bg: 'bg-red-400', glow: 'shadow-[0_0_8px_rgba(248,113,113,0.6)]' },
    orange: { bg: 'bg-orange-400', glow: 'shadow-[0_0_8px_rgba(251,146,60,0.6)]' },
    blue: { bg: 'bg-blue-400', glow: 'shadow-[0_0_8px_rgba(96,165,250,0.6)]' },
    yellow: { bg: 'bg-yellow-400', glow: 'shadow-[0_0_8px_rgba(250,204,21,0.6)]' },
  };
  const c = colorMap[color];

  return (
    <div className="flex items-center gap-1.5">
      <div className="relative">
        <div className={`${sizeMap[size]} rounded-full ${c.bg} ${c.glow}`} />
        <div className={`absolute inset-0 ${sizeMap[size]} rounded-full ${c.bg} animate-ping opacity-40`} />
      </div>
      {label && <span className="text-[10px] font-mono text-gray-400">{label}</span>}
    </div>
  );
}
