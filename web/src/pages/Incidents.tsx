import { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { ShieldAlert, Server, Users, Brain, Clock } from 'lucide-react';
import IncidentTimeline from '../components/IncidentTimeline';
import AlertBadge from '../components/AlertBadge';
import type { Incident, IncidentPhase } from '../lib/types';
import { api } from '../lib/api';

const phases: IncidentPhase[] = ['detection', 'containment', 'eradication', 'recovery', 'closed'];

export default function Incidents() {
  const [incidents, setIncidents] = useState<Incident[]>([]);
  const [phase, setPhase] = useState<IncidentPhase | 'all'>('all');
  const [selected, setSelected] = useState<Incident | null>(null);

  useEffect(() => {
    api.getIncidents().then(items => {
      setIncidents(items);
      setSelected(items[0] ?? null);
    });
  }, []);

  const filtered = phase === 'all' ? incidents : incidents.filter(i => i.phase === phase);

  return (
    <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} className="p-6 space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold gradient-text">Incident Response</h1>
          <p className="text-xs text-gray-500 font-mono mt-1">AI-GUIDED SECURITY INCIDENT LIFECYCLE</p>
        </div>
        <div className="glass-card px-4 py-3 rounded-xl text-right">
          <div className="text-2xl font-mono font-bold text-aegis-green">{incidents.filter(i => i.phase !== 'closed').length}</div>
          <div className="text-[10px] text-gray-500 font-mono">OPEN INCIDENTS</div>
        </div>
      </div>

      <div className="flex flex-wrap gap-2">
        <button onClick={() => setPhase('all')} className={`px-3 py-1.5 rounded-lg text-xs font-mono border ${phase === 'all' ? 'bg-aegis-green/10 text-aegis-green border-aegis-green/30' : 'bg-white/[0.03] text-gray-500 border-transparent hover:text-gray-300'}`}>
          all ({incidents.length})
        </button>
        {phases.map(p => (
          <button key={p} onClick={() => setPhase(p)} className={`px-3 py-1.5 rounded-lg text-xs font-mono border capitalize ${phase === p ? 'bg-aegis-blue/10 text-aegis-blue border-aegis-blue/30' : 'bg-white/[0.03] text-gray-500 border-transparent hover:text-gray-300'}`}>
            {p} ({incidents.filter(i => i.phase === p).length})
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 xl:grid-cols-5 gap-5">
        <div className="xl:col-span-2 space-y-3">
          {filtered.map((incident, index) => (
            <motion.button
              key={incident.id}
              initial={{ opacity: 0, y: 16 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: index * 0.04 }}
              onClick={() => setSelected(incident)}
              className={`w-full text-left glass-card rounded-xl p-4 border transition-all ${selected?.id === incident.id ? 'border-aegis-green/40 shadow-[0_0_25px_rgba(0,255,136,0.08)]' : 'border-white/5 hover:border-white/15'}`}
            >
              <div className="flex items-start justify-between gap-3 mb-3">
                <div>
                  <div className="text-[10px] font-mono text-gray-500 mb-1">{incident.id}</div>
                  <h3 className="text-sm font-semibold text-gray-200">{incident.title}</h3>
                </div>
                <AlertBadge severity={incident.severity} size="sm" />
              </div>
              <div className="grid grid-cols-2 gap-2 text-[10px] font-mono text-gray-500">
                <div className="flex items-center gap-1"><ShieldAlert className="w-3 h-3 text-aegis-orange" /> {incident.phase}</div>
                <div className="flex items-center gap-1"><Users className="w-3 h-3 text-aegis-blue" /> {incident.assignee}</div>
                <div className="flex items-center gap-1"><Server className="w-3 h-3 text-aegis-green" /> {incident.affectedSystems.length} systems</div>
                <div className="flex items-center gap-1"><Clock className="w-3 h-3 text-gray-500" /> {new Date(incident.lastUpdated).toLocaleTimeString()}</div>
              </div>
            </motion.button>
          ))}
        </div>

        <div className="xl:col-span-3 glass-card rounded-xl p-5 min-h-[560px]">
          {selected ? (
            <div className="space-y-5">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <div className="text-[10px] font-mono text-gray-500 mb-1">{selected.id}</div>
                  <h2 className="text-xl font-bold text-white">{selected.title}</h2>
                  <p className="text-xs text-gray-500 font-mono mt-1">Phase: <span className="text-aegis-blue capitalize">{selected.phase}</span></p>
                </div>
                <AlertBadge severity={selected.severity} />
              </div>

              <div className="p-4 rounded-xl bg-aegis-blue/5 border border-aegis-blue/10">
                <div className="flex items-center gap-2 mb-2 text-aegis-blue text-xs font-mono">
                  <Brain className="w-4 h-4" /> AI SUMMARY
                </div>
                <p className="text-sm text-gray-300 leading-relaxed">{selected.aiSummary}</p>
              </div>

              <div>
                <h3 className="text-sm font-semibold text-gray-300 mb-3">Affected Systems</h3>
                <div className="flex flex-wrap gap-2">
                  {selected.affectedSystems.map(system => (
                    <span key={system} className="px-2 py-1 rounded-lg bg-white/[0.04] border border-white/10 text-xs font-mono text-gray-400">{system}</span>
                  ))}
                </div>
              </div>

              <IncidentTimeline incident={selected} />
            </div>
          ) : (
            <div className="h-full flex items-center justify-center text-gray-600">Select an incident</div>
          )}
        </div>
      </div>
    </motion.div>
  );
}
