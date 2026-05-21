import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Search, Filter, Download, Trash2, Shield } from 'lucide-react';
import ThreatCard from '../components/ThreatCard';
import AlertBadge from '../components/AlertBadge';
import type { Threat, Severity } from '../lib/types';
import { api } from '../lib/api';

export default function Threats() {
  const [threats, setThreats] = useState<Threat[]>([]);
  const [filter, setFilter] = useState<Severity | 'all'>('all');
  const [search, setSearch] = useState('');
  const [selected, setSelected] = useState<Set<string>>(new Set());

  useEffect(() => {
    api.getThreats().then(setThreats);
  }, []);

  const filtered = threats.filter(t => {
    if (filter !== 'all' && t.severity !== filter) return false;
    if (search && !t.type.toLowerCase().includes(search.toLowerCase()) &&
        !t.sourceIp.includes(search) && !t.targetIp.includes(search) &&
        !t.description.toLowerCase().includes(search.toLowerCase())) return false;
    return true;
  });

  const severityCounts = {
    critical: threats.filter(t => t.severity === 'critical').length,
    high: threats.filter(t => t.severity === 'high').length,
    medium: threats.filter(t => t.severity === 'medium').length,
    low: threats.filter(t => t.severity === 'low').length,
    info: threats.filter(t => t.severity === 'info').length,
  };

  const toggleSelect = (id: string) => {
    setSelected(prev => {
      const next = new Set(prev);
      next.has(id) ? next.delete(id) : next.add(id);
      return next;
    });
  };

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="p-6 space-y-5">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold gradient-text">Threat Intelligence</h1>
          <p className="text-xs text-gray-500 font-mono mt-1">{threats.length} THREATS TRACKED • {threats.filter(t => t.status === 'active').length} ACTIVE</p>
        </div>
        <div className="flex items-center gap-3">
          <button className="glass-card px-3 py-2 rounded-lg text-xs text-gray-400 hover:text-white flex items-center gap-2 transition-colors">
            <Download className="w-3.5 h-3.5" /> Export
          </button>
          {selected.size > 0 && (
            <button className="glass-card px-3 py-2 rounded-lg text-xs text-red-400 hover:text-red-300 flex items-center gap-2 transition-colors border border-red-500/20">
              <Trash2 className="w-3.5 h-3.5" /> Bulk Actions ({selected.size})
            </button>
          )}
        </div>
      </div>

      {/* Severity Filters */}
      <div className="flex flex-wrap items-center gap-2">
        <button
          onClick={() => setFilter('all')}
          className={`px-3 py-1.5 rounded-lg text-xs font-mono transition-all ${
            filter === 'all' ? 'bg-white/10 text-white border border-white/20' : 'bg-white/[0.03] text-gray-500 hover:text-gray-300 border border-transparent'
          }`}
        >
          All ({threats.length})
        </button>
        {(['critical', 'high', 'medium', 'low', 'info'] as Severity[]).map(sev => (
          <button
            key={sev}
            onClick={() => setFilter(filter === sev ? 'all' : sev)}
            className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-mono transition-all ${
              filter === sev ? `severity-bg-${sev} severity-${sev} border` : 'bg-white/[0.03] text-gray-500 hover:text-gray-300 border border-transparent'
            }`}
          >
            {sev} ({severityCounts[sev]})
          </button>
        ))}
      </div>

      {/* Search */}
      <div className="relative">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-500" />
        <input
          type="text"
          placeholder="Search threats by type, IP, or description..."
          value={search}
          onChange={e => setSearch(e.target.value)}
          className="w-full bg-white/[0.03] border border-white/5 rounded-xl pl-10 pr-4 py-2.5 text-sm text-gray-200 placeholder-gray-600 focus:outline-none focus:border-aegis-green/30 focus:shadow-[0_0_15px_rgba(0,255,136,0.1)] transition-all"
        />
      </div>

      {/* Threat Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-4">
        {filtered.map((threat, i) => (
          <motion.div
            key={threat.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.03 }}
            className={`relative cursor-pointer ${selected.has(threat.id) ? 'ring-1 ring-aegis-green/40 rounded-xl' : ''}`}
            onClick={() => toggleSelect(threat.id)}
          >
            <ThreatCard threat={threat} />
          </motion.div>
        ))}
      </div>

      {filtered.length === 0 && (
        <div className="text-center py-20">
          <Shield className="w-12 h-12 text-gray-700 mx-auto mb-3" />
          <p className="text-gray-500">No threats match your filters</p>
        </div>
      )}
    </motion.div>
  );
}
