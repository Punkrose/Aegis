import { NavLink, useLocation } from 'react-router-dom';
import { motion } from 'framer-motion';
import {
  LayoutDashboard, ShieldAlert, Bell, FileWarning,
  Activity, Settings, Zap, ChevronLeft, ChevronRight
} from 'lucide-react';
import { useState, useEffect } from 'react';
import type { ThreatLevel } from '../lib/types';

const NAV_ITEMS = [
  { path: '/', icon: LayoutDashboard, label: 'Dashboard' },
  { path: '/threats', icon: ShieldAlert, label: 'Threats' },
  { path: '/alerts', icon: Bell, label: 'Alerts' },
  { path: '/incidents', icon: FileWarning, label: 'Incidents' },
  { path: '/metrics', icon: Activity, label: 'Metrics' },
  { path: '/settings', icon: Settings, label: 'Settings' },
];

const THREAT_LEVELS: { level: ThreatLevel; label: string }[] = [
  { level: 'green', label: 'LOW' },
  { level: 'yellow', label: 'GUARDED' },
  { level: 'orange', label: 'ELEVATED' },
  { level: 'red', label: 'SEVERE' },
];

export default function Sidebar() {
  const location = useLocation();
  const [collapsed, setCollapsed] = useState(false);
  const [threatLevel] = useState<ThreatLevel>('orange');
  const [systemTime, setSystemTime] = useState(new Date());

  useEffect(() => {
    const t = setInterval(() => setSystemTime(new Date()), 1000);
    return () => clearInterval(t);
  }, []);

  const currentLevel = THREAT_LEVELS.find(l => l.level === threatLevel)!;
  const levelColors = {
    green: { bg: 'bg-green-500/20', border: 'border-green-500/40', text: 'text-green-400', dot: 'bg-green-400' },
    yellow: { bg: 'bg-yellow-500/20', border: 'border-yellow-500/40', text: 'text-yellow-400', dot: 'bg-yellow-400' },
    orange: { bg: 'bg-orange-500/20', border: 'border-orange-500/40', text: 'text-orange-400', dot: 'bg-orange-400' },
    red: { bg: 'bg-red-500/20', border: 'border-red-500/40', text: 'text-red-400', dot: 'bg-red-400' },
  };
  const lc = levelColors[threatLevel];

  return (
    <motion.aside
      animate={{ width: collapsed ? 72 : 260 }}
      transition={{ duration: 0.3, ease: 'easeInOut' }}
      className="relative flex flex-col h-full bg-aegis-bg-light/80 backdrop-blur-xl border-r border-white/5 z-10"
    >
      {/* Header */}
      <div className="flex items-center gap-3 px-5 py-5 border-b border-white/5">
        <div className="relative flex-shrink-0">
          <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-aegis-green to-aegis-blue flex items-center justify-center">
            <Zap className="w-5 h-5 text-aegis-bg" />
          </div>
          <div className="absolute -top-0.5 -right-0.5 w-2.5 h-2.5 rounded-full bg-aegis-green pulse-dot pulse-dot-green" />
        </div>
        {!collapsed && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.1 }}>
            <h1 className="text-lg font-bold gradient-text leading-tight">AEGIS</h1>
            <p className="text-[10px] text-gray-500 font-mono tracking-widest">SECURITY OPS CENTER</p>
          </motion.div>
        )}
      </div>

      {/* Nav */}
      <nav className="flex-1 py-4 px-3 space-y-1 overflow-y-auto">
        {NAV_ITEMS.map(item => {
          const isActive = location.pathname === item.path;
          return (
            <NavLink
              key={item.path}
              to={item.path}
              className={`sidebar-item flex items-center gap-3 px-3 py-2.5 rounded-lg transition-all duration-200 group relative ${
                isActive
                  ? 'bg-aegis-green/10 text-aegis-green'
                  : 'text-gray-400 hover:text-gray-200 hover:bg-white/5'
              } ${isActive ? 'active' : ''}`}
            >
              <item.icon className={`w-5 h-5 flex-shrink-0 ${isActive ? 'text-aegis-green text-glow-green' : ''}`} />
              {!collapsed && (
                <span className="text-sm font-medium">{item.label}</span>
              )}
              {isActive && !collapsed && (
                <motion.div
                  layoutId="sidebar-indicator"
                  className="absolute right-2 w-1.5 h-1.5 rounded-full bg-aegis-green"
                  style={{ boxShadow: '0 0 8px rgba(0,255,136,0.6)' }}
                />
              )}
            </NavLink>
          );
        })}
      </nav>

      {/* Threat Level */}
      {!collapsed && (
        <div className="mx-3 mb-3">
          <div className={`glass-card p-3 rounded-xl border ${lc.border} ${lc.bg}`}>
            <div className="flex items-center justify-between mb-2">
              <span className="text-[10px] font-mono text-gray-500 tracking-wider">THREAT LEVEL</span>
              <div className="flex items-center gap-1.5">
                <div className={`w-2 h-2 rounded-full ${lc.dot} pulse-dot`} />
                <span className={`text-xs font-bold ${lc.text}`}>{currentLevel.label}</span>
              </div>
            </div>
            <div className="flex gap-1">
              {THREAT_LEVELS.map(l => (
                <div
                  key={l.level}
                  className={`h-1 flex-1 rounded-full transition-colors ${
                    THREAT_LEVELS.indexOf(l) <= THREAT_LEVELS.indexOf(currentLevel)
                      ? levelColors[l.level].dot
                      : 'bg-white/5'
                  }`}
                />
              ))}
            </div>
          </div>
        </div>
      )}

      {/* System Info */}
      <div className="px-3 pb-3 space-y-2">
        {!collapsed && (
          <div className="glass-card p-3 rounded-xl">
            <div className="text-[10px] font-mono text-gray-500 tracking-wider mb-1">SYSTEM TIME</div>
            <div className="text-sm font-mono text-aegis-blue text-glow-blue">
              {systemTime.toISOString().replace('T', ' ').slice(0, 19)}
            </div>
            <div className="flex items-center gap-1.5 mt-2">
              <div className="w-1.5 h-1.5 rounded-full bg-aegis-green" />
              <span className="text-[10px] text-gray-500">All systems operational</span>
            </div>
          </div>
        )}
        <button
          onClick={() => setCollapsed(!collapsed)}
          className="w-full flex items-center justify-center py-2 rounded-lg hover:bg-white/5 text-gray-500 hover:text-gray-300 transition-colors"
        >
          {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
        </button>
      </div>
    </motion.aside>
  );
}
