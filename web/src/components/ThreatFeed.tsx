import { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Radio, Shield } from 'lucide-react';
import AlertBadge from './AlertBadge';
import type { Threat, Severity } from '../lib/types';

const THREAT_FEED: Omit<Threat, 'id'>[] = [
  { type: 'Brute Force', severity: 'high', sourceIp: '185.220.101.34', targetIp: '10.0.1.15', targetPort: 22, timestamp: '', description: 'SSH brute force attempt - 2,847 attempts in 5 minutes', confidence: 94, status: 'active', protocol: 'SSH', geo: { country: 'RU', lat: 55.75, lng: 37.62 }, tags: ['automated'] },
  { type: 'SQL Injection', severity: 'critical', sourceIp: '45.33.32.156', targetIp: '10.0.2.8', targetPort: 443, timestamp: '', description: 'Blind SQL injection on /api/users endpoint', confidence: 97, status: 'active', protocol: 'HTTPS', geo: { country: 'CN', lat: 39.9, lng: 116.4 }, tags: ['targeted'] },
  { type: 'DDoS Attempt', severity: 'high', sourceIp: '198.51.100.0/24', targetIp: '10.0.1.1', targetPort: 80, timestamp: '', description: 'Volumetric UDP flood detected - 45 Gbps peak', confidence: 99, status: 'investigating', protocol: 'UDP', geo: { country: 'VN', lat: 21.0, lng: 105.8 }, tags: ['botnet'] },
  { type: 'Ransomware', severity: 'critical', sourceIp: '10.0.3.47', targetIp: '10.0.3.0/24', targetPort: 445, timestamp: '', description: 'LockBit 3.0 lateral movement via SMB', confidence: 96, status: 'active', protocol: 'SMB', geo: { country: 'US', lat: 37.77, lng: -122.42 }, tags: ['ransomware'] },
  { type: 'Phishing Campaign', severity: 'medium', sourceIp: '172.67.181.92', targetIp: 'mail.corp.local', targetPort: 993, timestamp: '', description: 'Credential harvesting via spoofed OAuth page', confidence: 82, status: 'investigating', protocol: 'HTTPS', geo: { country: 'BR', lat: -23.55, lng: -46.63 }, tags: ['espionage'] },
  { type: 'DNS Tunneling', severity: 'medium', sourceIp: '10.0.5.22', targetIp: '8.8.8.8', targetPort: 53, timestamp: '', description: 'Data exfiltration via encoded DNS TXT queries', confidence: 78, status: 'active', protocol: 'DNS', geo: { country: 'DE', lat: 52.52, lng: 13.41 }, tags: ['apt'] },
];

export default function ThreatFeed() {
  const [threats, setThreats] = useState<(Omit<Threat, 'id'> & { id: string; feedTime: string })[]>([]);
  const counterRef = useRef(0);

  useEffect(() => {
    const addThreat = () => {
      const base = THREAT_FEED[Math.floor(Math.random() * THREAT_FEED.length)];
      counterRef.current++;
      const newThreat = {
        ...base,
        id: `FD-${String(counterRef.current).padStart(4, '0')}`,
        feedTime: new Date().toLocaleTimeString(),
        timestamp: new Date().toISOString(),
      };
      setThreats(prev => [newThreat, ...prev].slice(0, 20));
    };

    // Add initial threats
    THREAT_FEED.slice(0, 3).forEach((t, i) => {
      setTimeout(() => {
        counterRef.current++;
        setThreats(prev => [...prev, { ...t, id: `FD-${String(counterRef.current).padStart(4, '0')}`, feedTime: new Date().toLocaleTimeString(), timestamp: new Date().toISOString() }]);
      }, i * 300);
    });

    const interval = setInterval(addThreat, 4000 + Math.random() * 6000);
    return () => clearInterval(interval);
  }, []);

  const severityColors: Record<Severity, string> = {
    critical: '#ff3366', high: '#ff8c00', medium: '#ffd700', low: '#00d4ff', info: '#6b7280',
  };

  return (
    <div className="glass-card rounded-xl overflow-hidden">
      <div className="flex items-center justify-between px-4 py-3 border-b border-white/5">
        <div className="flex items-center gap-2">
          <Radio className="w-4 h-4 text-aegis-green animate-pulse" />
          <span className="text-xs font-semibold text-gray-300">LIVE THREAT FEED</span>
        </div>
        <span className="text-[10px] font-mono text-gray-500">{threats.length} events</span>
      </div>
      <div className="max-h-[400px] overflow-y-auto">
        <AnimatePresence initial={false}>
          {threats.map(threat => (
            <motion.div
              key={threat.id}
              initial={{ opacity: 0, x: -20, height: 0 }}
              animate={{ opacity: 1, x: 0, height: 'auto' }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.3 }}
              className="px-4 py-2.5 border-b border-white/[0.03] hover:bg-white/[0.02] transition-colors"
            >
              <div className="flex items-center justify-between mb-1">
                <div className="flex items-center gap-2">
                  <div className="w-1.5 h-1.5 rounded-full" style={{ backgroundColor: severityColors[threat.severity], boxShadow: `0 0 6px ${severityColors[threat.severity]}` }} />
                  <span className="text-xs font-semibold text-gray-300">{threat.type}</span>
                </div>
                <span className="text-[10px] font-mono text-gray-500">{threat.feedTime}</span>
              </div>
              <p className="text-[11px] text-gray-400 ml-3.5 leading-relaxed">{threat.description}</p>
              <div className="flex items-center gap-3 ml-3.5 mt-1">
                <span className="text-[10px] font-mono text-aegis-blue">{threat.sourceIp}</span>
                <span className="text-[10px] text-gray-600">→</span>
                <span className="text-[10px] font-mono text-aegis-blue">{threat.targetIp}</span>
                <span className="ml-auto text-[10px] font-mono text-gray-600">{threat.confidence}% conf</span>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>
      </div>
    </div>
  );
}
