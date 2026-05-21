// Aegis AI SOC - TypeScript Types

export type Severity = 'critical' | 'high' | 'medium' | 'low' | 'info';
export type ThreatStatus = 'active' | 'investigating' | 'mitigated' | 'resolved';
export type AlertStatus = 'active' | 'acknowledged' | 'resolved';
export type IncidentPhase = 'detection' | 'containment' | 'eradication' | 'recovery' | 'closed';
export type ThreatLevel = 'green' | 'yellow' | 'orange' | 'red';

export interface Threat {
  id: string;
  type: string;
  severity: Severity;
  sourceIp: string;
  targetIp: string;
  targetPort: number;
  timestamp: string;
  description: string;
  confidence: number;
  status: ThreatStatus;
  protocol: string;
  geo?: { country: string; lat: number; lng: number };
  tags: string[];
}

export interface Alert {
  id: string;
  severity: Severity;
  source: string;
  message: string;
  timestamp: string;
  status: AlertStatus;
  assignedTo?: string;
  relatedThreatId?: string;
  metadata?: Record<string, string>;
}

export interface Incident {
  id: string;
  title: string;
  severity: Severity;
  phase: IncidentPhase;
  affectedSystems: string[];
  startTime: string;
  lastUpdated: string;
  assignee: string;
  aiSummary: string;
  timeline: TimelineEvent[];
  threatIds: string[];
}

export interface TimelineEvent {
  id: string;
  timestamp: string;
  event: string;
  actor: string;
  type: 'action' | 'detection' | 'escalation' | 'resolution' | 'note';
}

export interface SystemMetrics {
  timestamp: string;
  cpu: number;
  memory: number;
  networkIn: number;
  networkOut: number;
  diskRead: number;
  diskWrite: number;
  activeConnections: number;
  threatsPerMinute: number;
}

export interface DashboardStats {
  threatsDetected: number;
  activeAlerts: number;
  incidents: number;
  systemHealth: number;
  threatsTrend: number;
  alertsTrend: number;
  incidentsTrend: number;
  healthTrend: number;
}

export interface Settings {
  apiEndpoint: string;
  alertThresholds: {
    critical: number;
    high: number;
    medium: number;
  };
  notifications: {
    email: boolean;
    slack: boolean;
    webhook: boolean;
    webhookUrl: string;
  };
  aiModel: {
    name: string;
    confidenceThreshold: number;
    autoMitigate: boolean;
    maxConcurrentScans: number;
  };
  scanInterval: number;
  retentionDays: number;
}
