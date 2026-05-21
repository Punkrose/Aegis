import { Shield, ExternalLink } from 'lucide-react';
import type { Threat } from '../lib/types';
import AlertBadge from './AlertBadge';

export default function ThreatCard({ threat }: { threat: Threat }) {
  const isActive = threat.status === 'active';
  const confidenceColor =
    threat.confidence >= 90 ? 'text-red-400' :
    threat.confidence >= 75 ? 'text-orange-400' :
    threat.confidence >= 60 ? 'text-yellow-400' : 'text-blue-400';

  return (
    <div className={`glass-card p-4 rounded-xl group hover:border-aegis-green/20 transition-all duration-300 ${
      isActive ? 'border-l-2 border-l-red-500/60' : ''
    }`}>
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-2.5">
          <div className="relative">
            <Shield className={`w-5 h-5 ${isActive ? 'text-red-400' : 'text-gray-500'}`} />
            {isActive && (
              <div className="absolute inset-0 w-5 h-5 rounded-full bg-red-400/20 animate-ping" />
            )}
          </div>
          <div>
            <h3 className="text-sm font-semibold text-gray-200 group-hover:text-white transition-colors">
              {threat.type}
            </h3>
            <span className="text-[10px] font-mono text-gray-500">{threat.id}</span>
          </div>
        </div>
        <AlertBadge severity={threat.severity} />
      </div>

      <p className="text-xs text-gray-400 mb-3 line-clamp-2 leading-relaxed">{threat.description}</p>

      <div className="grid grid-cols-2 gap-2 mb-3">
        <div className="bg-white/[0.02] rounded-lg px-2.5 py-1.5">
          <span className="text-[10px] font-mono text-gray-500 block">SOURCE</span>
          <span className="text-xs font-mono text-aegis-blue">{threat.sourceIp}</span>
        </div>
        <div className="bg-white/[0.02] rounded-lg px-2.5 py-1.5">
          <span className="text-[10px] font-mono text-gray-500 block">TARGET</span>
          <span className="text-xs font-mono text-aegis-blue">{threat.targetIp}:{threat.targetPort}</span>
        </div>
      </div>

      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <span className="text-[10px] font-mono text-gray-500">{threat.protocol}</span>
          <span className="text-[10px] text-gray-600">•</span>
          <span className="text-[10px] font-mono text-gray-500">
            {new Date(threat.timestamp).toLocaleTimeString()}
          </span>
        </div>
        <div className="flex items-center gap-1.5">
          <span className="text-[10px] font-mono text-gray-500">AI CONF:</span>
          <span className={`text-xs font-bold font-mono ${confidenceColor}`}>{threat.confidence}%</span>
        </div>
      </div>

      {threat.tags.length > 0 && (
        <div className="flex gap-1.5 mt-2.5 flex-wrap">
          {threat.tags.map(tag => (
            <span key={tag} className="text-[9px] font-mono px-1.5 py-0.5 rounded bg-aegis-purple/10 text-purple-400 border border-purple-500/20">
              {tag}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}
