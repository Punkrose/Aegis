import type { Incident } from '../lib/types';
import AlertBadge from './AlertBadge';
import { Clock, Cpu, ArrowRight } from 'lucide-react';

const PHASE_CONFIG = {
  detection: { color: 'text-red-400', bg: 'bg-red-500/20', border: 'border-red-500/40', icon: '🔍' },
  containment: { color: 'text-orange-400', bg: 'bg-orange-500/20', border: 'border-orange-500/40', icon: '🛡️' },
  eradication: { color: 'text-yellow-400', bg: 'bg-yellow-500/20', border: 'border-yellow-500/40', icon: '⚡' },
  recovery: { color: 'text-blue-400', bg: 'bg-blue-500/20', border: 'border-blue-500/40', icon: '🔄' },
  closed: { color: 'text-green-400', bg: 'bg-green-500/20', border: 'border-green-500/40', icon: '✅' },
};

export default function IncidentTimeline({ incident }: { incident: Incident }) {
  const phaseEntries = Object.entries(PHASE_CONFIG) as [keyof typeof PHASE_CONFIG, typeof PHASE_CONFIG[keyof typeof PHASE_CONFIG]][];
  const currentPhaseIdx = phaseEntries.findIndex(([k]) => k === incident.phase);

  return (
    <div className="glass-card rounded-xl overflow-hidden">
      <div className="p-4 border-b border-white/5">
        <div className="flex items-start justify-between mb-2">
          <div>
            <h3 className="text-sm font-semibold text-gray-200">{incident.title}</h3>
            <span className="text-[10px] font-mono text-gray-500">{incident.id}</span>
          </div>
          <AlertBadge severity={incident.severity} />
        </div>

        {/* Phase Progress */}
        <div className="flex items-center gap-1 mt-3">
          {phaseEntries.map(([key, config], i) => (
            <div key={key} className="flex items-center flex-1">
              <div className={`flex items-center gap-1.5 px-2 py-1 rounded-md text-[10px] font-mono ${
                i <= currentPhaseIdx ? `${config.bg} ${config.color} ${config.border} border` : 'bg-white/[0.02] text-gray-600'
              }`}>
                <span>{config.icon}</span>
                <span className="hidden lg:inline capitalize">{key}</span>
              </div>
              {i < phaseEntries.length - 1 && (
                <ArrowRight className={`w-3 h-3 mx-0.5 flex-shrink-0 ${i < currentPhaseIdx ? 'text-gray-500' : 'text-gray-700'}`} />
              )}
            </div>
          ))}
        </div>
      </div>

      {/* Affected Systems */}
      <div className="px-4 py-3 border-b border-white/[0.03]">
        <span className="text-[10px] font-mono text-gray-500 block mb-1.5">AFFECTED SYSTEMS</span>
        <div className="flex flex-wrap gap-1.5">
          {incident.affectedSystems.map(sys => (
            <span key={sys} className="text-[10px] font-mono px-2 py-0.5 rounded bg-red-500/10 text-red-400 border border-red-500/20">
              {sys}
            </span>
          ))}
        </div>
      </div>

      {/* AI Summary */}
      <div className="px-4 py-3 border-b border-white/[0.03]">
        <div className="flex items-center gap-1.5 mb-1.5">
          <Cpu className="w-3 h-3 text-aegis-blue" />
          <span className="text-[10px] font-mono text-aegis-blue tracking-wider">AI ANALYSIS</span>
        </div>
        <p className="text-xs text-gray-400 leading-relaxed">{incident.aiSummary}</p>
      </div>

      {/* Timeline */}
      <div className="px-4 py-3">
        <span className="text-[10px] font-mono text-gray-500 block mb-3">TIMELINE</span>
        <div className="space-y-0">
          {incident.timeline.slice(0, 5).map((evt, i) => (
            <div key={evt.id} className="flex gap-3 relative pb-4 last:pb-0">
              {i < 4 && <div className="absolute left-[7px] top-4 w-px h-full bg-white/5" />}
              <div className={`w-4 h-4 rounded-full flex-shrink-0 mt-0.5 flex items-center justify-center ${
                evt.type === 'detection' ? 'bg-red-500/20 ring-1 ring-red-500/40' :
                evt.type === 'escalation' ? 'bg-orange-500/20 ring-1 ring-orange-500/40' :
                evt.type === 'resolution' ? 'bg-green-500/20 ring-1 ring-green-500/40' :
                'bg-blue-500/20 ring-1 ring-blue-500/40'
              }`}>
                <div className={`w-1.5 h-1.5 rounded-full ${
                  evt.type === 'detection' ? 'bg-red-400' :
                  evt.type === 'escalation' ? 'bg-orange-400' :
                  evt.type === 'resolution' ? 'bg-green-400' :
                  'bg-blue-400'
                }`} />
              </div>
              <div className="flex-1 min-w-0">
                <p className="text-xs text-gray-300 leading-relaxed">{evt.event}</p>
                <div className="flex items-center gap-2 mt-0.5">
                  <span className="text-[10px] font-mono text-gray-500">{evt.actor}</span>
                  <span className="text-[10px] text-gray-600">•</span>
                  <span className="text-[10px] font-mono text-gray-500">
                    {new Date(evt.timestamp).toLocaleString()}
                  </span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Footer */}
      <div className="px-4 py-2.5 bg-white/[0.01] border-t border-white/[0.03] flex items-center justify-between">
        <div className="flex items-center gap-1.5 text-[10px] font-mono text-gray-500">
          <Clock className="w-3 h-3" />
          <span>Assigned: {incident.assignee}</span>
        </div>
        <span className="text-[10px] font-mono text-gray-500">
          Updated: {new Date(incident.lastUpdated).toLocaleString()}
        </span>
      </div>
    </div>
  );
}
