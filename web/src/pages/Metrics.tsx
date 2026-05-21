import { useEffect, useMemo, useState } from 'react';
import { motion } from 'framer-motion';
import { Cpu, HardDrive, Network, RadioTower, Activity, Clock } from 'lucide-react';
import MetricChart from '../components/MetricChart';
import StatusIndicator from '../components/StatusIndicator';
import type { SystemMetrics } from '../lib/types';
import { api } from '../lib/api';

type Range = '1h' | '6h' | '24h' | '7d';
const ranges: Range[] = ['1h', '6h', '24h', '7d'];

function StatTile({ label, value, unit, icon: Icon, color }: { label: string; value: number; unit: string; icon: typeof Cpu; color: string }) {
  const danger = value > 85;
  return (
    <div className={`glass-card rounded-xl p-4 border ${danger ? 'border-red-500/30 shadow-[0_0_20px_rgba(255,51,102,0.08)]' : 'border-white/5'}`}>
      <div className="flex items-start justify-between mb-3">
        <div className={`w-10 h-10 rounded-xl ${color} flex items-center justify-center shadow-lg`}>
          <Icon className="w-5 h-5 text-white" />
        </div>
        <StatusIndicator color={danger ? 'red' : 'green'} size="xs" />
      </div>
      <div className="text-3xl font-mono font-bold text-white">{value.toFixed(value > 100 ? 0 : 1)}<span className="text-sm text-gray-500 ml-1">{unit}</span></div>
      <div className="text-xs text-gray-500 mt-1">{label}</div>
    </div>
  );
}

export default function Metrics() {
  const [metrics, setMetrics] = useState<SystemMetrics[]>([]);
  const [range, setRange] = useState<Range>('1h');
  const [updatedAt, setUpdatedAt] = useState(new Date());

  useEffect(() => {
    const load = async () => {
      setMetrics(await api.getMetricsHistory());
      setUpdatedAt(new Date());
    };
    load();
    const interval = setInterval(load, 2000);
    return () => clearInterval(interval);
  }, []);

  const visible = useMemo(() => {
    const count = range === '1h' ? 60 : range === '6h' ? 100 : range === '24h' ? 130 : 150;
    return metrics.slice(-count).map(m => ({
      time: new Date(m.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
      cpu: m.cpu,
      memory: m.memory,
      networkIn: m.networkIn,
      networkOut: m.networkOut,
      diskRead: m.diskRead,
      diskWrite: m.diskWrite,
      connections: m.activeConnections,
      threats: m.threatsPerMinute,
    }));
  }, [metrics, range]);

  const latest = metrics[metrics.length - 1];

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="p-6 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold gradient-text">Telemetry & Anomalies</h1>
          <p className="text-xs text-gray-500 font-mono mt-1">LIVE INFRASTRUCTURE METRICS WITH ANOMALY ZONES</p>
        </div>
        <div className="flex items-center gap-3">
          <div className="hidden md:flex items-center gap-2 text-xs font-mono text-gray-500 glass-card px-3 py-2 rounded-lg">
            <Clock className="w-3 h-3" /> Updated {updatedAt.toLocaleTimeString()}
          </div>
          <div className="flex p-1 rounded-xl bg-white/[0.03] border border-white/5">
            {ranges.map(r => (
              <button key={r} onClick={() => setRange(r)} className={`px-3 py-1.5 rounded-lg text-xs font-mono transition-all ${range === r ? 'bg-aegis-green/10 text-aegis-green' : 'text-gray-500 hover:text-gray-300'}`}>{r}</button>
            ))}
          </div>
        </div>
      </div>

      {latest && (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4">
          <StatTile label="CPU Usage" value={latest.cpu} unit="%" icon={Cpu} color="bg-gradient-to-br from-aegis-green to-emerald-500" />
          <StatTile label="Memory Pressure" value={latest.memory} unit="%" icon={Activity} color="bg-gradient-to-br from-aegis-blue to-cyan-500" />
          <StatTile label="Network In" value={latest.networkIn} unit="Mbps" icon={Network} color="bg-gradient-to-br from-purple-500 to-fuchsia-500" />
          <StatTile label="Threat Rate" value={latest.threatsPerMinute} unit="/min" icon={RadioTower} color="bg-gradient-to-br from-red-500 to-orange-500" />
        </div>
      )}

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <div className="glass-card rounded-xl p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-semibold text-gray-300">CPU Usage</h2>
            <span className="text-[10px] font-mono text-red-400">ANOMALY ZONE &gt; 85%</span>
          </div>
          <MetricChart data={visible} dataKey="cpu" color="#00ff88" gradientId="cpuLarge" height={260} unit="%" showGrid />
        </div>
        <div className="glass-card rounded-xl p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-semibold text-gray-300">Memory Usage</h2>
            <span className="text-[10px] font-mono text-red-400">ANOMALY ZONE &gt; 85%</span>
          </div>
          <MetricChart data={visible} dataKey="memory" color="#00d4ff" gradientId="memLarge" height={260} unit="%" showGrid />
        </div>
        <div className="glass-card rounded-xl p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-semibold text-gray-300">Network Throughput</h2>
            <HardDrive className="w-4 h-4 text-aegis-blue" />
          </div>
          <MetricChart data={visible} dataKey="networkIn" color="#a855f7" gradientId="netLarge" height={260} unit=" Mbps" showGrid />
        </div>
        <div className="glass-card rounded-xl p-5">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-semibold text-gray-300">Threats Per Minute</h2>
            <RadioTower className="w-4 h-4 text-red-400" />
          </div>
          <MetricChart data={visible} dataKey="threats" color="#ff3366" gradientId="threatLarge" height={260} unit="/min" showGrid />
        </div>
      </div>
    </motion.div>
  );
}
