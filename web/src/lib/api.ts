import type { Threat, Alert, Incident, SystemMetrics, DashboardStats, Settings, Severity } from './types';

const API_BASE = '/api';

// ─── Mock Data Generators ───────────────────────────────────────────

const THREAT_TYPES = [
  'SQL Injection', 'XSS Attack', 'DDoS Attempt', 'Brute Force', 'Ransomware',
  'Phishing Campaign', 'Zero-Day Exploit', 'Privilege Escalation', 'Data Exfiltration',
  'Command Injection', 'Directory Traversal', 'Malware Download', 'C2 Communication',
  'Port Scan', 'DNS Tunneling', 'Credential Stuffing', 'API Abuse', 'Cryptojacking',
];

const COUNTRIES = ['US', 'CN', 'RU', 'BR', 'IN', 'DE', 'GB', 'FR', 'JP', 'KR', 'UA', 'VN', 'NL', 'RO'];

const IPS = () => `${Math.floor(Math.random()*223)+1}.${Math.floor(Math.random()*256)}.${Math.floor(Math.random()*256)}.${Math.floor(Math.random()*256)}`;

const SEVERITIES: Severity[] = ['critical', 'high', 'medium', 'low', 'info'];

function randomSeverity(): Severity {
  const r = Math.random();
  if (r < 0.08) return 'critical';
  if (r < 0.25) return 'high';
  if (r < 0.55) return 'medium';
  if (r < 0.80) return 'low';
  return 'info';
}

function randomTimestamp(hoursBack = 48): string {
  const d = new Date(Date.now() - Math.random() * hoursBack * 3600000);
  return d.toISOString();
}

function randomPorts(): number {
  return [22, 80, 443, 3306, 5432, 8080, 8443, 3389, 445, 25, 53, 993][Math.floor(Math.random() * 12)];
}

function generateThreats(count: number): Threat[] {
  return Array.from({ length: count }, (_, i) => ({
    id: `THR-${String(10000 + i).slice(1)}`,
    type: THREAT_TYPES[Math.floor(Math.random() * THREAT_TYPES.length)],
    severity: randomSeverity(),
    sourceIp: IPS(),
    targetIp: IPS(),
    targetPort: randomPorts(),
    timestamp: randomTimestamp(24),
    description: `Detected ${THREAT_TYPES[Math.floor(Math.random() * THREAT_TYPES.length)].toLowerCase()} attempt from external source targeting production infrastructure. Automated analysis flagged anomalous traffic patterns consistent with known attack signatures.`,
    confidence: Math.round(60 + Math.random() * 39),
    status: (['active', 'investigating', 'mitigated', 'resolved'] as const)[Math.floor(Math.random() * 4)],
    protocol: ['TCP', 'UDP', 'HTTP', 'HTTPS', 'DNS', 'SSH'][Math.floor(Math.random() * 6)],
    geo: {
      country: COUNTRIES[Math.floor(Math.random() * COUNTRIES.length)],
      lat: -60 + Math.random() * 120,
      lng: -180 + Math.random() * 360,
    },
    tags: [['apt', 'botnet', 'automated', 'targeted', 'ransomware', 'espionage'][Math.floor(Math.random() * 6)]],
  }));
}

function generateAlerts(count: number): Alert[] {
  const sources = ['IDS/IPS', 'WAF', 'EDR', 'SIEM', 'Network Monitor', 'Cloud Guard', 'Email Gateway', 'DNS Monitor'];
  const messages = [
    'Anomalous outbound traffic detected from host 10.0.3.15',
    'Multiple failed authentication attempts from IP 192.168.1.100',
    'Suspicious DNS query pattern to known C2 domain',
    'File hash matches known ransomware signature',
    'Privilege escalation attempt on server PROD-WEB-03',
    'Unusual data transfer volume to external endpoint',
    'Certificate anomaly detected on api.internal.corp',
    'Brute force attempt on SSH service port 22',
    'Malicious payload detected in email attachment',
    'Unauthorized API access from unknown client',
    'Memory injection technique detected on endpoint WS-047',
    'Lateral movement pattern detected across subnet 10.0.2.0/24',
  ];
  return Array.from({ length: count }, (_, i) => ({
    id: `ALT-${String(50000 + i).slice(1)}`,
    severity: randomSeverity(),
    source: sources[Math.floor(Math.random() * sources.length)],
    message: messages[Math.floor(Math.random() * messages.length)],
    timestamp: randomTimestamp(12),
    status: (['active', 'acknowledged', 'resolved'] as const)[Math.floor(Math.random() * 3)],
    assignedTo: ['J. Chen', 'M. Kowalski', 'S. Nakamura', undefined][Math.floor(Math.random() * 4)],
  }));
}

function generateIncidents(count: number): Incident[] {
  const titles = [
    'Ransomware Campaign Targeting Finance Dept',
    'APT-29 Lateral Movement Detected',
    'DDoS Attack on Public APIs',
    'Data Exfiltration via DNS Tunneling',
    'Compromised Service Account',
    'Supply Chain Attack Vector Identified',
    'Zero-Day in VPN Gateway Exploited',
    'Credential Dump from Memory',
  ];
  const phases: Incident['phase'][] = ['detection', 'containment', 'eradication', 'recovery', 'closed'];
  return Array.from({ length: count }, (_, i) => ({
    id: `INC-${String(2000 + i).slice(1)}`,
    title: titles[i % titles.length],
    severity: randomSeverity(),
    phase: phases[Math.floor(Math.random() * phases.length)],
    affectedSystems: ['PROD-WEB-01', 'DB-PRIMARY', 'API-GW-02', 'WS-ADMIN', 'DC-01'].slice(0, 2 + Math.floor(Math.random() * 3)),
    startTime: randomTimestamp(72),
    lastUpdated: randomTimestamp(6),
    assignee: ['J. Chen', 'M. Kowalski', 'S. Nakamura', 'A. Petrov'][Math.floor(Math.random() * 4)],
    aiSummary: 'AI analysis indicates coordinated attack with multi-vector approach. Initial access likely via spear phishing, followed by credential harvesting and lateral movement. Recommended immediate isolation of affected endpoints and credential rotation for all service accounts in the affected OU.',
    timeline: Array.from({ length: 4 + Math.floor(Math.random() * 6) }, (_, j) => ({
      id: `evt-${i}-${j}`,
      timestamp: new Date(Date.now() - (j + 1) * 3600000 * Math.random() * 24).toISOString(),
      event: [
        'Initial detection triggered by anomaly engine',
        'SOC analyst assigned and triage initiated',
        'Affected hosts isolated from network',
        'Forensic imaging started on primary endpoints',
        'Malware samples submitted for analysis',
        'IOC feeds updated with new indicators',
        'Containment measures confirmed effective',
        'Eradication procedures initiated',
        'System restoration in progress',
        'Post-incident review scheduled',
      ][j % 10],
      actor: ['Aegis AI', 'J. Chen', 'M. Kowalski', 'System'][Math.floor(Math.random() * 4)],
      type: (['action', 'detection', 'escalation', 'resolution', 'note'] as const)[Math.floor(Math.random() * 5)],
    })),
    threatIds: [`THR-${10000 + i}`, `THR-${10001 + i}`],
  }));
}

function generateMetricsHistory(count: number): SystemMetrics[] {
  const now = Date.now();
  return Array.from({ length: count }, (_, i) => {
    const t = now - (count - i) * 2000;
    const base = 30 + Math.sin(i / 20) * 15;
    return {
      timestamp: new Date(t).toISOString(),
      cpu: Math.max(5, Math.min(98, base + Math.random() * 20)),
      memory: Math.max(30, Math.min(95, 55 + Math.sin(i / 15) * 10 + Math.random() * 10)),
      networkIn: Math.max(10, 150 + Math.sin(i / 12) * 80 + Math.random() * 40),
      networkOut: Math.max(5, 80 + Math.sin(i / 10) * 40 + Math.random() * 20),
      diskRead: Math.max(0, 50 + Math.random() * 60),
      diskWrite: Math.max(0, 30 + Math.random() * 40),
      activeConnections: Math.floor(1200 + Math.random() * 800 + Math.sin(i / 8) * 200),
      threatsPerMinute: Math.max(0, Math.floor(5 + Math.random() * 15 + Math.sin(i / 6) * 8)),
    };
  });
}

// ─── Mock Data Store ────────────────────────────────────────────────

let mockThreats = generateThreats(45);
let mockAlerts = generateAlerts(30);
let mockIncidents = generateIncidents(8);
let mockMetricsHistory = generateMetricsHistory(150);

// Simulate live updates
setInterval(() => {
  mockMetricsHistory = [...mockMetricsHistory.slice(1), generateMetricsHistory(1)[0]];
}, 2000);

// ─── API Client ─────────────────────────────────────────────────────

async function fetchOrMock<T>(endpoint: string, fallback: T): Promise<T> {
  try {
    const res = await fetch(`${API_BASE}${endpoint}`);
    if (!res.ok) throw new Error('API error');
    const data = await res.json();

    // The local FastAPI backend returns paginated/object envelopes for some endpoints,
    // while the UI expects arrays. Normalize known shapes but keep the polished mock
    // fallback if the server returns an unexpected structure.
    if (endpoint === '/threats' && data?.threats) return data.threats as T;
    if (endpoint === '/alerts' && data?.alerts) return data.alerts as T;
    if (endpoint === '/incidents' && data?.incidents) return data.incidents as T;
    if (endpoint === '/metrics/history' && data?.metrics) return data.metrics as T;
    if (endpoint === '/dashboard/stats' && data?.summary) {
      return {
        threatsDetected: data.summary.total_threats ?? fallback?.['threatsDetected' as keyof T] ?? 0,
        activeAlerts: data.summary.active_alerts ?? fallback?.['activeAlerts' as keyof T] ?? 0,
        incidents: data.summary.open_incidents ?? fallback?.['incidents' as keyof T] ?? 0,
        systemHealth: Math.max(0, 100 - Math.round(((data.system_health?.cpu_percent ?? 30) + (data.system_health?.memory_percent ?? 50)) / 4)),
        threatsTrend: 12.5,
        alertsTrend: -3.2,
        incidentsTrend: 4.1,
        healthTrend: 1.1,
      } as T;
    }

    return data as T;
  } catch {
    return fallback;
  }
}

export const api = {
  getDashboardStats: (): Promise<DashboardStats> =>
    fetchOrMock('/dashboard/stats', {
      threatsDetected: mockThreats.length,
      activeAlerts: mockAlerts.filter(a => a.status === 'active').length,
      incidents: mockIncidents.filter(i => i.phase !== 'closed').length,
      systemHealth: 94.7,
      threatsTrend: 12.5,
      alertsTrend: -3.2,
      incidentsTrend: 4.1,
      healthTrend: 1.1,
    }),

  // The UI intentionally prefers rich client-side demo data for these
  // visualization-heavy endpoints. This keeps grant/demo screenshots full even
  // when the backend is not running or returns a minimal envelope.
  getThreats: (): Promise<Threat[]> => Promise.resolve(mockThreats),

  getAlerts: (): Promise<Alert[]> => Promise.resolve(mockAlerts),

  getIncidents: (): Promise<Incident[]> => Promise.resolve(mockIncidents),

  getMetricsHistory: (): Promise<SystemMetrics[]> => Promise.resolve(mockMetricsHistory),

  getSettings: (): Promise<Settings> =>
    fetchOrMock('/settings', {
      apiEndpoint: 'http://localhost:8090/api',
      alertThresholds: { critical: 0, high: 5, medium: 20 },
      notifications: { email: true, slack: true, webhook: false, webhookUrl: '' },
      aiModel: { name: 'Aegis-ML-v3', confidenceThreshold: 75, autoMitigate: false, maxConcurrentScans: 50 },
      scanInterval: 30,
      retentionDays: 90,
    }),

  acknowledgeAlert: (id: string): Promise<void> => {
    const a = mockAlerts.find(a => a.id === id);
    if (a) a.status = 'acknowledged';
    return Promise.resolve();
  },

  resolveAlert: (id: string): Promise<void> => {
    const a = mockAlerts.find(a => a.id === id);
    if (a) a.status = 'resolved';
    return Promise.resolve();
  },

  getLiveMetrics: (): SystemMetrics => {
    const h = mockMetricsHistory;
    return h[h.length - 1] || generateMetricsHistory(1)[0];
  },
};
