"""
Aegis API Server
================

FastAPI-based REST API for the Aegis AI Security Operations Center.
Provides endpoints for threat analysis, alert management, system metrics,
and security incident tracking.

Runs on port 8090 by default. Includes CORS for frontend integration.
"""

from __future__ import annotations

import logging
import time
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Any, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from aegis.engine.alert_manager import AlertManager
from aegis.engine.anomaly_detector import AnomalyDetector
from aegis.engine.log_parser import LogParser
from aegis.engine.threat_detector import ThreatDetector
from aegis.models.threat import (
    Alert,
    AlertStatus,
    AnomalyReport,
    IncidentPhase,
    LogEntry,
    SecurityIncident,
    Severity,
    SystemMetric,
    Threat,
)
from aegis.utils.mock_data import (
    generate_mock_alerts,
    generate_mock_incidents,
    generate_mock_metrics,
    generate_mock_threats,
)

# ---------------------------------------------------------------------------
# Logging
# ---------------------------------------------------------------------------

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(name)s | %(levelname)s | %(message)s",
)
logger = logging.getLogger("aegis.api")

# ---------------------------------------------------------------------------
# Global state (in-memory for demo; swap with DB in production)
# ---------------------------------------------------------------------------

threat_detector = ThreatDetector()
log_parser = LogParser()
anomaly_detector = AnomalyDetector()
alert_manager = AlertManager()

_threats: list[Threat] = []
_incidents: list[SecurityIncident] = []
_system_metrics: list[SystemMetric] = []
_anomaly_reports: list[AnomalyReport] = []

_start_time: float = time.time()


# ---------------------------------------------------------------------------
# Application lifespan
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load mock data on startup for demo mode."""
    global _threats, _incidents, _system_metrics, _anomaly_reports

    logger.info("Loading demo data...")
    _threats = generate_mock_threats(count=30)
    mock_alerts = generate_mock_alerts(count=20)
    for alert in mock_alerts:
        alert_manager._alerts[alert.id] = alert
    _incidents = generate_mock_incidents(count=5)
    _system_metrics = generate_mock_metrics(count=60)
    _anomaly_reports = anomaly_detector.analyze_all(_system_metrics)

    logger.info(
        f"Demo data loaded: {len(_threats)} threats, "
        f"{len(mock_alerts)} alerts, {len(_incidents)} incidents, "
        f"{len(_system_metrics)} metric points, {len(_anomaly_reports)} anomalies"
    )
    yield
    logger.info("Aegis API shutting down.")


# ---------------------------------------------------------------------------
# FastAPI app
# ---------------------------------------------------------------------------

app = FastAPI(
    title="Aegis AI Security Operations Center",
    description=(
        "AI-powered security monitoring, threat detection, and incident response API. "
        "Provides real-time log analysis, anomaly detection, alert management, and "
        "security incident tracking."
    ),
    version="0.1.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Request / Response schemas
# ---------------------------------------------------------------------------

class AnalyzeLogsRequest(BaseModel):
    """Request body for log analysis endpoint."""
    logs: list[str]
    source_hint: str = "auto"


class CreateIncidentRequest(BaseModel):
    """Request body for incident creation."""
    title: str
    description: str
    severity: Severity = Severity.MEDIUM
    affected_systems: list[str] = []
    tags: list[str] = []


class AcknowledgeAlertRequest(BaseModel):
    """Request body for alert acknowledgement."""
    assigned_to: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    uptime_seconds: float
    timestamp: str


# ---------------------------------------------------------------------------
# Routes: Health
# ---------------------------------------------------------------------------

@app.get("/api/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """Health check endpoint. Returns service status and uptime."""
    return HealthResponse(
        status="healthy",
        version="0.1.0",
        uptime_seconds=round(time.time() - _start_time, 2),
        timestamp=datetime.utcnow().isoformat(),
    )


# ---------------------------------------------------------------------------
# Routes: Dashboard
# ---------------------------------------------------------------------------

@app.get("/api/dashboard", tags=["Dashboard"])
async def get_dashboard():
    """
    Get dashboard overview with aggregated security statistics.

    Returns threat counts by severity, alert summary, recent activity,
    and system health indicators.
    """
    threat_by_severity: dict[str, int] = {}
    for t in _threats:
        key = t.severity.value
        threat_by_severity[key] = threat_by_severity.get(key, 0) + 1

    alert_stats = alert_manager.get_alert_stats()

    recent_threats = sorted(_threats, key=lambda t: t.timestamp, reverse=True)[:5]
    recent_alerts = alert_manager.get_active_alerts(limit=5)

    # Anomaly summary
    anomaly_count = len(_anomaly_reports)
    unresolved_anomalies = sum(1 for a in _anomaly_reports if not a.is_resolved)

    # System health (latest metric)
    latest_metric = _system_metrics[-1] if _system_metrics else None

    return {
        "summary": {
            "total_threats": len(_threats),
            "total_alerts": alert_stats["total"],
            "active_alerts": alert_stats.get("active", 0) + alert_stats.get("escalated", 0),
            "total_incidents": len(_incidents),
            "open_incidents": sum(1 for inc in _incidents if inc.status != "closed"),
            "total_anomalies": anomaly_count,
            "unresolved_anomalies": unresolved_anomalies,
        },
        "threats_by_severity": threat_by_severity,
        "alert_stats": alert_stats,
        "recent_threats": [t.model_dump() for t in recent_threats],
        "recent_alerts": [a.model_dump() for a in recent_alerts],
        "system_health": {
            "cpu_percent": latest_metric.cpu_percent if latest_metric else 0,
            "memory_percent": latest_metric.memory_percent if latest_metric else 0,
            "disk_percent": latest_metric.disk_percent if latest_metric else 0,
            "hostname": latest_metric.hostname if latest_metric else "unknown",
        } if latest_metric else None,
    }


# ---------------------------------------------------------------------------
# Routes: Threats
# ---------------------------------------------------------------------------

@app.get("/api/threats", tags=["Threats"])
async def list_threats(
    severity: Optional[Severity] = None,
    threat_type: Optional[str] = None,
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    """List detected threats with optional filtering."""
    results = _threats

    if severity:
        results = [t for t in results if t.severity == severity]
    if threat_type:
        results = [t for t in results if t.threat_type.value == threat_type]

    total = len(results)
    results = results[offset:offset + limit]

    return {
        "total": total,
        "offset": offset,
        "limit": limit,
        "threats": [t.model_dump() for t in results],
    }


@app.post("/api/threats/analyze", tags=["Threats"])
async def analyze_logs(request: AnalyzeLogsRequest):
    """
    Analyze raw log lines for threats.

    Parses log lines using the specified format hint (auto-detected by default),
    then runs threat detection on the parsed entries.
    """
    if not request.logs:
        raise HTTPException(status_code=400, detail="No log lines provided")

    # Parse logs
    entries: list[LogEntry] = []
    for line in request.logs:
        entry = log_parser.parse_line(line, source_hint=request.source_hint)
        if entry:
            entries.append(entry)

    if not entries:
        return {
            "message": "No valid log entries could be parsed",
            "parsed_count": 0,
            "threats": [],
            "anomalies": [],
        }

    # Detect threats
    threats = threat_detector.analyze_logs(entries)
    anomalies = threat_detector.detect_anomalies(entries)

    # Auto-create alerts for detected threats
    if threats:
        alert_manager.bulk_create_from_threats(threats)

    # Store threats
    _threats.extend(threats)

    return {
        "message": f"Analyzed {len(entries)} log entries",
        "parsed_count": len(entries),
        "threats_count": len(threats),
        "anomalies_count": len(anomalies),
        "threats": [t.model_dump() for t in threats],
        "anomalies": anomalies,
    }


# ---------------------------------------------------------------------------
# Routes: Alerts
# ---------------------------------------------------------------------------

@app.get("/api/alerts", tags=["Alerts"])
async def list_alerts(
    status: Optional[AlertStatus] = None,
    severity: Optional[Severity] = None,
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    """List security alerts with optional filtering."""
    alerts = alert_manager.get_all_alerts(
        status=status,
        severity=severity,
        limit=limit,
        offset=offset,
    )
    stats = alert_manager.get_alert_stats()

    return {
        "total": stats["total"],
        "stats": stats,
        "offset": offset,
        "limit": limit,
        "alerts": [a.model_dump() for a in alerts],
    }


@app.post("/api/alerts/{alert_id}/acknowledge", tags=["Alerts"])
async def acknowledge_alert(alert_id: str, request: AcknowledgeAlertRequest = AcknowledgeAlertRequest()):
    """Acknowledge an active alert."""
    try:
        alert = alert_manager.acknowledge_alert(alert_id, assigned_to=request.assigned_to)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    return {"message": "Alert acknowledged", "alert": alert.model_dump()}


@app.post("/api/alerts/{alert_id}/resolve", tags=["Alerts"])
async def resolve_alert(alert_id: str):
    """Resolve an alert."""
    try:
        alert = alert_manager.resolve_alert(alert_id)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    return {"message": "Alert resolved", "alert": alert.model_dump()}


# ---------------------------------------------------------------------------
# Routes: Metrics
# ---------------------------------------------------------------------------

@app.get("/api/metrics", tags=["Metrics"])
async def get_metrics(
    hostname: Optional[str] = None,
    limit: int = Query(60, ge=1, le=1000),
):
    """
    Get system metrics time-series data.

    Returns metric snapshots with optional hostname filtering and
    associated anomaly reports.
    """
    metrics = _system_metrics
    if hostname:
        metrics = [m for m in metrics if m.hostname == hostname]

    metrics = metrics[-limit:]

    # Include relevant anomalies
    anomaly_summary = {
        "total": len(_anomaly_reports),
        "cpu_spikes": sum(1 for a in _anomaly_reports if a.anomaly_type == "cpu_spike"),
        "memory_issues": sum(1 for a in _anomaly_reports if "memory" in a.anomaly_type),
        "network_anomalies": sum(1 for a in _anomaly_reports if "network" in a.anomaly_type),
    }

    return {
        "count": len(metrics),
        "metrics": [m.model_dump() for m in metrics],
        "anomaly_summary": anomaly_summary,
        "anomalies": [a.model_dump() for a in _anomaly_reports],
    }


# ---------------------------------------------------------------------------
# Routes: Incidents
# ---------------------------------------------------------------------------

@app.get("/api/incidents", tags=["Incidents"])
async def list_incidents(
    status: Optional[str] = None,
    severity: Optional[Severity] = None,
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
):
    """List security incidents with optional filtering."""
    results = _incidents

    if status:
        results = [i for i in results if i.status == status]
    if severity:
        results = [i for i in results if i.severity == severity]

    total = len(results)
    results = results[offset:offset + limit]

    return {
        "total": total,
        "offset": offset,
        "limit": limit,
        "incidents": [i.model_dump() for i in results],
    }


@app.post("/api/incidents", tags=["Incidents"])
async def create_incident(request: CreateIncidentRequest):
    """Create a new security incident."""
    incident = SecurityIncident(
        title=request.title,
        description=request.description,
        severity=request.severity,
        affected_systems=request.affected_systems,
        tags=request.tags,
        timeline=[
            {
                "timestamp": datetime.utcnow().isoformat(),
                "event": "Incident created via API",
                "analyst": "api_user",
            }
        ],
    )
    _incidents.append(incident)
    logger.info(f"Incident created: {incident.title} [{incident.severity.value}]")
    return {"message": "Incident created", "incident": incident.model_dump()}


@app.get("/api/incidents/{incident_id}", tags=["Incidents"])
async def get_incident(incident_id: str):
    """Get a specific incident by ID."""
    for incident in _incidents:
        if incident.id == incident_id:
            return incident.model_dump()
    raise HTTPException(status_code=404, detail="Incident not found")


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------

def main():
    """Start the Aegis API server."""
    import uvicorn
    logger.info("Starting Aegis AI Security Operations Center on port 8090...")
    uvicorn.run(
        "aegis.api.server:app",
        host="0.0.0.0",
        port=8090,
        reload=False,
        log_level="info",
    )


if __name__ == "__main__":
    main()
