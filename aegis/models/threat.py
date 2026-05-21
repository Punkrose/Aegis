"""
Aegis Models - Threat and Security Data Models
================================================

Pydantic models representing threats, alerts, log entries, system metrics,
anomaly reports, and security incidents. All models include rich metadata
for comprehensive security event tracking.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from enum import Enum
from typing import Any, Optional

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Enumerations
# ---------------------------------------------------------------------------

class Severity(str, Enum):
    """Severity levels for security events and alerts."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class AlertStatus(str, Enum):
    """Lifecycle states for security alerts."""
    ACTIVE = "active"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    ESCALATED = "escalated"


class ThreatType(str, Enum):
    """Classification of detected security threats."""
    SQL_INJECTION = "sql_injection"
    XSS = "xss"
    BRUTE_FORCE = "brute_force"
    DDOS = "ddos"
    MALWARE = "malware"
    PHISHING = "phishing"
    PRIVILEGE_ESCALATION = "privilege_escalation"
    DATA_EXFILTRATION = "data_exfiltration"
    UNAUTHORIZED_ACCESS = "unauthorized_access"
    SUSPICIOUS_ACTIVITY = "suspicious_activity"
    PORT_SCAN = "port_scan"
    COMMAND_INJECTION = "command_injection"
    PATH_TRAVERSAL = "path_traversal"
    RECONNAISSANCE = "reconnaissance"
    UNKNOWN = "unknown"


class IncidentPhase(str, Enum):
    """NIST-aligned incident response lifecycle phases."""
    IDENTIFICATION = "identification"
    CONTAINMENT = "containment"
    ERADICATION = "eradication"
    RECOVERY = "recovery"
    LESSONS_LEARNED = "lessons_learned"


# ---------------------------------------------------------------------------
# Data Models
# ---------------------------------------------------------------------------

class LogEntry(BaseModel):
    """Normalized log entry from any source (Apache, Nginx, syslog, JSON)."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    source: str = Field(..., description="Log source identifier (e.g., 'apache', 'nginx', 'syslog')")
    ip: Optional[str] = Field(None, description="Client IP address")
    method: Optional[str] = Field(None, description="HTTP method (GET, POST, etc.)")
    path: Optional[str] = Field(None, description="Request URI path")
    status: Optional[int] = Field(None, description="HTTP response status code")
    user_agent: Optional[str] = Field(None, description="Client User-Agent string")
    message: str = Field("", description="Raw log message or body")
    metadata: dict[str, Any] = Field(default_factory=dict, description="Additional log-specific fields")


class Threat(BaseModel):
    """A detected security threat with classification and context."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    threat_type: ThreatType = Field(..., description="Category of the detected threat")
    severity: Severity = Field(..., description="Severity assessment of the threat")
    source_ip: Optional[str] = Field(None, description="IP address of the attacker")
    target: Optional[str] = Field(None, description="Target system, endpoint, or resource")
    description: str = Field(..., description="Human-readable threat description")
    indicators: list[str] = Field(default_factory=list, description="IOC indicators or evidence")
    log_entries: list[str] = Field(default_factory=list, description="Related log entry IDs")
    confidence: float = Field(0.5, ge=0.0, le=1.0, description="Detection confidence score (0-1)")
    mitre_tactic: Optional[str] = Field(None, description="MITRE ATT&CK tactic")
    mitre_technique: Optional[str] = Field(None, description="MITRE ATT&CK technique ID")
    recommended_action: Optional[str] = Field(None, description="Suggested remediation steps")
    metadata: dict[str, Any] = Field(default_factory=dict)


class Alert(BaseModel):
    """A security alert with lifecycle tracking."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    title: str = Field(..., description="Short alert title")
    description: str = Field(..., description="Detailed alert description")
    severity: Severity = Field(..., description="Alert severity level")
    status: AlertStatus = Field(default=AlertStatus.ACTIVE, description="Current alert status")
    source: str = Field(..., description="System or component that generated the alert")
    threat_id: Optional[str] = Field(None, description="Related threat ID")
    assigned_to: Optional[str] = Field(None, description="Analyst assigned to this alert")
    acknowledged_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    tags: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class SystemMetric(BaseModel):
    """A system performance or health metric measurement."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    hostname: str = Field(..., description="Host machine name")
    cpu_percent: float = Field(0.0, ge=0.0, le=100.0, description="CPU usage percentage")
    memory_percent: float = Field(0.0, ge=0.0, le=100.0, description="Memory usage percentage")
    memory_used_mb: float = Field(0.0, description="Memory used in megabytes")
    memory_total_mb: float = Field(0.0, description="Total memory in megabytes")
    disk_percent: float = Field(0.0, ge=0.0, le=100.0, description="Disk usage percentage")
    network_bytes_sent: int = Field(0, description="Total bytes sent")
    network_bytes_recv: int = Field(0, description="Total bytes received")
    network_connections: int = Field(0, description="Active network connections")
    load_average_1m: float = Field(0.0, description="1-minute load average")
    load_average_5m: float = Field(0.0, description="5-minute load average")
    load_average_15m: float = Field(0.0, description="15-minute load average")
    process_count: int = Field(0, description="Number of running processes")
    metadata: dict[str, Any] = Field(default_factory=dict)


class AnomalyReport(BaseModel):
    """Report of an detected anomaly in system metrics or behavior."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    anomaly_type: str = Field(..., description="Type of anomaly detected (cpu_spike, memory_leak, etc.)")
    severity: Severity = Field(..., description="Anomaly severity")
    metric_name: str = Field(..., description="Name of the anomalous metric")
    expected_value: float = Field(..., description="Expected (normal) value")
    observed_value: float = Field(..., description="Actual observed value")
    z_score: Optional[float] = Field(None, description="Statistical z-score if applicable")
    description: str = Field(..., description="Human-readable anomaly description")
    is_resolved: bool = Field(False, description="Whether the anomaly has resolved")
    metadata: dict[str, Any] = Field(default_factory=dict)


class SecurityIncident(BaseModel):
    """A security incident tracking full response lifecycle."""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    title: str = Field(..., description="Incident title")
    description: str = Field(..., description="Detailed incident description")
    severity: Severity = Field(..., description="Incident severity")
    phase: IncidentPhase = Field(default=IncidentPhase.IDENTIFICATION, description="Current response phase")
    status: str = Field("open", description="Incident status: open, investigating, contained, closed")
    threats: list[str] = Field(default_factory=list, description="Related threat IDs")
    alerts: list[str] = Field(default_factory=list, description="Related alert IDs")
    affected_systems: list[str] = Field(default_factory=list, description="Affected hosts/services")
    assigned_to: Optional[str] = Field(None, description="Lead responder")
    timeline: list[dict[str, Any]] = Field(default_factory=list, description="Incident timeline events")
    resolution: Optional[str] = Field(None, description="Resolution summary")
    closed_at: Optional[datetime] = None
    tags: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)
