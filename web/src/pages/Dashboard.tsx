import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import {
  ShieldAlert, Bell, Activity, Heart, TrendingUp, TrendingDown,
  AlertTriangle, Globe
} from 'lucide-react';
import MetricChart from '../components/MetricChart';
import ThreatFeed from '../components/ThreatFeed';
import StatusIndicator from '../components/StatusIndicator';
import AlertBadge from '../components/AlertBadge';
import type { DashboardStats, SystemMetrics, Incident, Threat } from '../lib/types';
import { api } from '../lib/api';

const cardVariants = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0 },
};

const stagger = {
  animate: { transition: { staggerChildren: 0.08 } },
};

export default function Dashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [metrics, setMetrics] = useState<SystemMetrics[]>([]);
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [threats, setThreats] = useState<Threat[]>([]);
  const [clock, setClock] = useState(new Date());

  useEffect(() => {
    const load = async () => {
      const [s, m, i, t] = await Promise.all([
        api.getDashboardStats(),
        api.getMetricsHistory(),
        api.getIncidents(),
        api.getThreats(),
      ]);
      setStats(s);
      setMetrics(m.slice(-60));
      setIncidents(i);
      setThreats(t);
    };
    load();
    const interval = setInterval(async () => {
      const m = await api.getMetricsHistory();
      setMetrics(m.slice(-60));
      const s = await api.getDashboardStats();
      setStats(s);
    }, 2000);
    const clockInt = setInterval(() => setClock(new Date()), 1000);
    return () => { clearInterval(interval); clearInterval(clockInt); };
  }, []);

  const metricCards = stats ? [
    { label: 'Threats Detected', value: stats.threatsDetected, trend: stats.threatsTrend, icon: ShieldAlert, color: 'from-red-500 to-orange-500', glow: 'shadow-red-500/20' },
    { label: 'Active Alerts', value: stats.activeAlerts, trend: stats.alertsTrend, icon: Bell, color: 'from-yellow-500 to-orange-500', glow: 'shadow-yellow-500/20' },
    { label: 'Open Incidents', value: stats.incidents, trend: stats.incidentsTrend, icon: AlertTriangle, color: 'from-blue-500 to-purple-500', glow: 'shadow-blue-500/20' },
    { label: 'System Health', value: `${stats.systemHealth}%`, trend: stats.healthTrend, icon: Heart, color: 'from-green-500 to-emerald-500', glow: 'shadow-green-500/20' },
  ] : [];

  const chartData = metrics.map((m, i) => ({
    time: new Date(m.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' }),
    cpu: m.cpu,
    memory: m.memory,
    network: m.networkIn,
    threats: m.threatsPerMinute,
  }));

  // Threat map dots (random positions for visual effect)
  const mapDots = threats.slice(0, 15).map((t, i) => ({
    x: 10 + (t.geo?.lng ?? 0) / 360 * 80,
    y: 10 + ((t.geo?.lat ?? 0) + 90) / 180 * 80,
    severity: t.severity,
  }));

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="p-6 space-y-6"
    >
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold gradient-text">Security Operations Center</h1>
          <p className="text-xs text-gray-500 font-mono mt-1">REAL-TIME THREAT MONITORING & RESPONSE</p>
        </div>
        <div className="flex items-center gap-4">
          <StatusIndicator color="green" label="ALL SYSTEMS ONLINE" />
          <div className="text-right">
            <div className="text-sm font-mono text-aegis-blue text-glow-blue">
              {clock.toISOString().replace('T', ' ').slice(0, 19)}
            </div>
            <div className="text-[10px] text-gray-500 font-mono">UTC</div>
          </div>
        </div>
      </div>

      {/* Metric Cards */}
      <motion.div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-4" variants={stagger} initial="initial" animate="animate">
        {metricCards.map((card, i) => (
          <motion.div key={card.label} variants={cardVariants} className="glass-card p-5 rounded-xl group">
            <div className="flex items-start justify-between mb-3">
              <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${card.color} flex items-center justify-center shadow-lg ${card.glow}`}>
                <card.icon className="w-5 h-5 text-white" />
              </div>
              <div className={`flex items-center gap-1 text-xs font-mono ${card.trend >= 0 ? 'text-red-400' : 'text-green-400'}`}>
                {card.trend >= 0 ? <TrendingUp className="w-3 h-3" /> : <TrendingDown className="w-3 h-3" />}
                {Math.abs(card.trend)}%
              </div>
            </div>
            <div className="text-3xl font-bold text-white font-mono mb-1">{card.value}</div>
            <div className="text-xs text-gray-500">{card.label}</div>
          </motion.div>
        ))}
      </motion.div>

      {/* Charts + Feed Row */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-6">
        {/* CPU & Memory Chart */}
        <div className="xl:col-span-1 glass-card rounded-xl p-4">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-semibold text-gray-300">CPU & Memory</h2>
            <span className="text-[10px] font-mono text-gray-500">LAST 2 MIN</span>
          </div>
          <MetricChart data={chartData} dataKey="cpu" color="#00ff88" gradientId="cpuGrad" height={180} unit="%" />
          <div className="mt-2">
            <MetricChart data={chartData} dataKey="memory" color="#00d4ff" gradientId="memGrad" height={120} unit="%" />
          </div>
        </div>

        {/* Network Chart */}
        <div className="xl:col-span-1 glass-card rounded-xl p-4">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-sm font-semibold text-gray-300">Network & Threats</h2>
            <span className="text-[10px] font-mono text-gray-500">LIVE</span>
          </div>
          <MetricChart data={chartData} dataKey="network" color="#a855f7" gradientId="netGrad" height={180} unit=" Mbps" showGrid />
          <div className="mt-2">
            <MetricChart data={chartData} dataKey="threats" color="#ff3366" gradientId="thrGrad" height={120} unit="/min" />
          </div>
        </div>

        {/* Threat Feed */}
        <div className="xl:col-span-1">
          <ThreatFeed />
        </div>
      </div>

      {/* Bottom Row: Threat Map + Incidents */}
      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        {/* Mini Threat Map */}
        <div className="glass-card rounded-xl p-4">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <Globe className="w-4 h-4 text-aegis-blue" />
              <h2 className="text-sm font-semibold text-gray-300">Global Threat Map</h2>
            </div>
            <span className="text-[10px] font-mono text-gray-500">{threats.length} ACTIVE</span>
          </div>
          <div className="relative w-full aspect-[2/1] bg-aegis-bg rounded-lg overflow-hidden grid-bg-fine">
            {/* Simplified world map outline using CSS */}
            <svg viewBox="0 0 100 50" className="w-full h-full opacity-20">
              <path d="M10,25 Q15,15 25,18 Q30,10 40,15 Q50,8 55,14 Q60,10 70,16 Q80,12 85,20 Q90,18 92,25 Q90,35 80,32 Q70,38 60,35 Q50,40 40,36 Q30,40 20,35 Q15,38 10,30 Z"
                fill="rgba(0,212,255,0.1)" stroke="rgba(0,212,255,0.2)" strokeWidth="0.3" />
            </svg>
            {/* Threat dots */}
            {mapDots.map((dot, i) => (
              <div
                key={i}
                className="map-dot"
                style={{
                  left: `${Math.max(5, Math.min(95, dot.x))}%`,
                  top: `${Math.max(5, Math.min(95, dot.y))}%`,
                  backgroundColor: dot.severity === 'critical' ? '#ff3366' : dot.severity === 'high' ? '#ff8c00' : dot.severity === 'medium' ? '#ffd700' : '#00d4ff',
                  boxShadow: `0 0 8px ${dot.severity === 'critical' ? 'rgba(255,51,102,0.6)' : dot.severity === 'high' ? 'rgba(255,140,0,0.6)' : 'rgba(0,212,255,0.6)'}`,
                }}
              />
            ))}
            {/* Grid overlay */}
            <div className="absolute inset-0 grid-bg opacity-50" />
          </div>
        </div>

        {/* Recent Incidents */}
        <div className="glass-card rounded-xl p-4">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <Activity className="w-4 h-4 text-aegis-orange" />
              <h2 className="text-sm font-semibold text-gray-300">Recent Incidents</h2>
            </div>
            <span className="text-[10px] font-mono text-gray-500">{incidents.length} TOTAL</span>
          </div>
          <div className="space-y-2.5 max-h-[340px] overflow-y-auto">
            {incidents.slice(0, 6).map((inc, i) => (
              <motion.div
                key={inc.id}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.05 }}
                className="flex items-center gap-3 p-3 rounded-lg bg-white/[0.02] hover:bg-white/[0.04] transition-colors border-l-2"
                style={{
                  borderLeftColor: inc.severity === 'critical' ? '#ff3366' : inc.severity === 'high' ? '#ff8c00' : inc.severity === 'medium' ? '#ffd700' : '#00d4ff',
                }}
              >
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="text-xs font-mono text-gray-400">{inc.id}</span>
                    <AlertBadge severity={inc.severity} size="sm" />
                  </div>
                  <h4 className="text-xs font-medium text-gray-300 truncate">{inc.title}</h4>
                  <div className="flex items-center gap-2 mt-1">
                    <span className="text-[10px] font-mono text-aegis-blue capitalize px-1.5 py-0.5 rounded bg-aegis-blue/10 border border-aegis-blue/20">
                      {inc.phase}
                    </span>
                    <span className="text-[10px] text-gray-500">{inc.assignee}</span>
                  </div>
                </div>
                <div className="text-right flex-shrink-0">
                  <span className="text-[10px] font-mono text-gray-500 block">
                    {new Date(inc.lastUpdated).toLocaleDateString()}
                  </span>
                  <span className="text-[10px] font-mono text-gray-600">
                    {new Date(inc.lastUpdated).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                  </span>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </div>
    </motion.div>
  );
}
