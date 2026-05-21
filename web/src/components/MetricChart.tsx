import { useMemo } from 'react';
import {
  AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer
} from 'recharts';

interface MetricChartProps {
  data: any[];
  dataKey: string;
  xKey?: string;
  color?: string;
  gradientId?: string;
  height?: number;
  showGrid?: boolean;
  unit?: string;
  anomalyZones?: { start: number; end: number }[];
}

export default function MetricChart({
  data,
  dataKey,
  xKey = 'time',
  color = '#00ff88',
  gradientId,
  height = 200,
  showGrid = true,
  unit = '%',
  anomalyZones = [],
}: MetricChartProps) {
  const gId = gradientId || `grad-${dataKey}`;

  const CustomTooltip = ({ active, payload, label }: any) => {
    if (!active || !payload?.length) return null;
    return (
      <div className="glass-card px-3 py-2 rounded-lg border border-white/10">
        <p className="text-[10px] font-mono text-gray-500">{label}</p>
        <p className="text-sm font-mono font-bold" style={{ color }}>
          {payload[0].value.toFixed(1)}{unit}
        </p>
      </div>
    );
  };

  return (
    <ResponsiveContainer width="100%" height={height}>
      <AreaChart data={data} margin={{ top: 5, right: 5, left: -20, bottom: 0 }}>
        <defs>
          <linearGradient id={gId} x1="0" y1="0" x2="0" y2="1">
            <stop offset="5%" stopColor={color} stopOpacity={0.3} />
            <stop offset="95%" stopColor={color} stopOpacity={0.02} />
          </linearGradient>
        </defs>
        {showGrid && (
          <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.03)" />
        )}
        <XAxis
          dataKey={xKey}
          tick={{ fontSize: 10, fill: '#4b5563', fontFamily: 'JetBrains Mono' }}
          axisLine={{ stroke: 'rgba(255,255,255,0.05)' }}
          tickLine={false}
        />
        <YAxis
          tick={{ fontSize: 10, fill: '#4b5563', fontFamily: 'JetBrains Mono' }}
          axisLine={false}
          tickLine={false}
        />
        <Tooltip content={<CustomTooltip />} />
        {anomalyZones.map((z, i) => (
          <CartesianGrid
            key={i}
            horizontalPoints={[]}
            verticalPoints={[]}
            stroke="rgba(255,51,102,0.15)"
          />
        ))}
        <Area
          type="monotone"
          dataKey={dataKey}
          stroke={color}
          strokeWidth={2}
          fill={`url(#${gId})`}
          dot={false}
          activeDot={{ r: 4, stroke: color, strokeWidth: 2, fill: '#0a0a0f' }}
          animationDuration={1500}
          animationEasing="ease-in-out"
        />
      </AreaChart>
    </ResponsiveContainer>
  );
}
