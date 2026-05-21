import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Bell, CheckCircle, Clock, Eye } from 'lucide-react';
import AlertBadge from '../components/AlertBadge';
import StatusIndicator from '../components/StatusIndicator';
import type { Alert, AlertStatus } from '../lib/types';
import { api } from '../lib/api';

const TABS: { key: AlertStatus | 'all'; label: string }[] = [
  { key: 'all', label: 'All' },
  { key: 'active', label: 'Active' },
  { key: 'acknowledged', label: 'Acknowledged' },
  { key: 'resolved', label: 'Resolved' },
];

export default function Alerts() {
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [tab, setTab] = useState<AlertStatus | 'all'>('all');
  const [actionLoading, setActionLoading] = useState<string | null>(null);

  useEffect(() => {
    api.getAlerts().then(setAlerts);
  }, []);

  const filtered = tab === 'all' ? alerts : alerts.filter(a => a.status === tab);

  const handleAcknowledge = async (id: string) => {
    setActionLoading(id);
    await api.acknowledgeAlert(id);
    setAlerts(prev => prev.map(a => a.id === id ? { ...a, status: 'acknowledged' } : a));
    setActionLoading(null);
  };

  const handleResolve = async (id: string) => {
    setActionLoading(id);
    await api.resolveAlert(id);
    setAlerts(prev => prev.map(a => a.id === id ? { ...a, status: 'resolved' } : a));
    setActionLoading(null);
  };

  const tabCounts = {
    all: alerts.length,
    active: alerts.filter(a => a.status === 'active').length,
    acknowledged: alerts.filter(a => a.status === 'acknowledged').length,
    resolved: alerts.filter(a => a.status === 'resolved').length,
  };

  const statusIcons = {
    active: <StatusIndicator color="red" size="xs" />,
    acknowledged: <StatusIndicator color="orange" size="xs" />,
    resolved: <StatusIndicator color="green" size="xs" />,
  };

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="p-6 space-y-5">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold gradient-text">Alert Management</h1>
        <p className="text-xs text-gray-500 font-mono mt-1">MONITORING & TRIAGE CENTER</p>
      </div>

      {/* Tabs */}
      <div className="flex items-center gap-1 p-1 bg-white/[0.03] rounded-xl w-fit">
        {TABS.map(t => (
          <button
            key={t.key}
            onClick={() => setTab(t.key)}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg text-xs font-medium transition-all ${
              tab === t.key
                ? 'bg-aegis-green/10 text-aegis-green shadow-[0_0_10px_rgba(0,255,136,0.1)]'
                : 'text-gray-500 hover:text-gray-300'
            }`}
          >
            {t.label}
            <span className={`text-[10px] font-mono px-1.5 py-0.5 rounded-full ${
              tab === t.key ? 'bg-aegis-green/20 text-aegis-green' : 'bg-white/5 text-gray-600'
            }`}>
              {tabCounts[t.key]}
            </span>
          </button>
        ))}
      </div>

      {/* Alert List */}
      <div className="space-y-3">
        <AnimatePresence mode="popLayout">
          {filtered.map((alert, i) => (
            <motion.div
              key={alert.id}
              layout
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, x: -100 }}
              transition={{ delay: i * 0.03 }}
              className={`glass-card p-4 rounded-xl border-l-2 transition-all ${
                alert.status === 'active' ? 'border-l-red-500/60' :
                alert.status === 'acknowledged' ? 'border-l-orange-500/60' :
                'border-l-green-500/60'
              }`}
            >
              <div className="flex items-start justify-between">
                <div className="flex items-start gap-3 flex-1 min-w-0">
                  <div className="mt-0.5">{statusIcons[alert.status]}</div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-1 flex-wrap">
                      <span className="text-[10px] font-mono text-gray-500">{alert.id}</span>
                      <AlertBadge severity={alert.severity} size="sm" />
                      <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-white/5 text-gray-500">
                        {alert.source}
                      </span>
                    </div>
                    <p className="text-sm text-gray-300 leading-relaxed">{alert.message}</p>
                    <div className="flex items-center gap-3 mt-2">
                      <span className="text-[10px] font-mono text-gray-500 flex items-center gap-1">
                        <Clock className="w-3 h-3" />
                        {new Date(alert.timestamp).toLocaleString()}
                      </span>
                      {alert.assignedTo && (
                        <span className="text-[10px] font-mono text-aegis-blue">
                          Assigned: {alert.assignedTo}
                        </span>
                      )}
                    </div>
                  </div>
                </div>

                {/* Actions */}
                <div className="flex items-center gap-2 ml-3 flex-shrink-0">
                  {alert.status === 'active' && (
                    <button
                      onClick={() => handleAcknowledge(alert.id)}
                      disabled={actionLoading === alert.id}
                      className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-mono bg-orange-500/10 text-orange-400 border border-orange-500/20 hover:bg-orange-500/20 transition-colors disabled:opacity-50"
                    >
                      <Eye className="w-3 h-3" /> Ack
                    </button>
                  )}
                  {alert.status !== 'resolved' && (
                    <button
                      onClick={() => handleResolve(alert.id)}
                      disabled={actionLoading === alert.id}
                      className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-mono bg-green-500/10 text-green-400 border border-green-500/20 hover:bg-green-500/20 transition-colors disabled:opacity-50"
                    >
                      <CheckCircle className="w-3 h-3" /> Resolve
                    </button>
                  )}
                  {alert.status === 'resolved' && (
                    <span className="text-[10px] font-mono text-green-500/50 flex items-center gap-1">
                      <CheckCircle className="w-3 h-3" /> Resolved
                    </span>
                  )}
                </div>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>

      {filtered.length === 0 && (
        <div className="text-center py-20">
          <Bell className="w-12 h-12 text-gray-700 mx-auto mb-3" />
          <p className="text-gray-500">No {tab !== 'all' ? tab : ''} alerts found</p>
        </div>
      )}
    </motion.div>
  );
}
