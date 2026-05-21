"""
Aegis Alert Manager
===================

Alert lifecycle management system for the Aegis SOC platform.
Handles alert creation, acknowledgement, escalation, and resolution
with full state tracking and audit trail.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Optional

from aegis.models.threat import Alert, AlertStatus, Severity

logger = logging.getLogger("aegis.engine.alert_manager")


class AlertManager:
    """
    Security alert lifecycle manager.

    Manages the full lifecycle of security alerts from creation through
    acknowledgement to resolution, with support for filtering, searching,
    and status tracking.

    Alerts are stored in-memory for demo/development use. In production,
    swap the internal store with a database-backed implementation.
    """

    def __init__(self) -> None:
        self._alerts: dict[str, Alert] = {}

    # ------------------------------------------------------------------
    # Lifecycle operations
    # ------------------------------------------------------------------

    def create_alert(
        self,
        title: str,
        description: str,
        severity: Severity,
        source: str,
        threat_id: Optional[str] = None,
        tags: Optional[list[str]] = None,
        metadata: Optional[dict] = None,
    ) -> Alert:
        """
        Create a new security alert.

        Args:
            title: Short alert title.
            description: Detailed alert description.
            severity: Alert severity level.
            source: System or component generating the alert.
            threat_id: Optional related threat ID.
            tags: Optional tags for categorization.
            metadata: Optional additional metadata.

        Returns:
            The created Alert object.
        """
        alert = Alert(
            title=title,
            description=description,
            severity=severity,
            status=AlertStatus.ACTIVE,
            source=source,
            threat_id=threat_id,
            tags=tags or [],
            metadata=metadata or {},
        )
        self._alerts[alert.id] = alert
        logger.info(f"Alert created: [{severity.value.upper()}] {title} (id={alert.id})")
        return alert

    def acknowledge_alert(
        self,
        alert_id: str,
        assigned_to: Optional[str] = None,
    ) -> Optional[Alert]:
        """
        Acknowledge an active alert, optionally assigning it to an analyst.

        Args:
            alert_id: The alert ID to acknowledge.
            assigned_to: Analyst name/ID to assign the alert to.

        Returns:
            Updated Alert if found, None otherwise.

        Raises:
            ValueError: If the alert is not in an acknowledgeable state.
        """
        alert = self._alerts.get(alert_id)
        if not alert:
            logger.warning(f"Alert not found: {alert_id}")
            return None

        if alert.status not in (AlertStatus.ACTIVE, AlertStatus.ESCALATED):
            raise ValueError(
                f"Cannot acknowledge alert in '{alert.status.value}' status. "
                f"Alert must be 'active' or 'escalated'."
            )

        alert.status = AlertStatus.ACKNOWLEDGED
        alert.acknowledged_at = datetime.utcnow()
        if assigned_to:
            alert.assigned_to = assigned_to

        logger.info(f"Alert acknowledged: {alert_id} by {assigned_to or 'unassigned'}")
        return alert

    def resolve_alert(
        self,
        alert_id: str,
        resolution_notes: Optional[str] = None,
    ) -> Optional[Alert]:
        """
        Resolve an alert, marking it as closed.

        Args:
            alert_id: The alert ID to resolve.
            resolution_notes: Optional notes about how the alert was resolved.

        Returns:
            Updated Alert if found, None otherwise.

        Raises:
            ValueError: If the alert is already resolved.
        """
        alert = self._alerts.get(alert_id)
        if not alert:
            logger.warning(f"Alert not found: {alert_id}")
            return None

        if alert.status == AlertStatus.RESOLVED:
            raise ValueError(f"Alert {alert_id} is already resolved.")

        alert.status = AlertStatus.RESOLVED
        alert.resolved_at = datetime.utcnow()
        if resolution_notes:
            alert.metadata["resolution_notes"] = resolution_notes

        logger.info(f"Alert resolved: {alert_id}")
        return alert

    def escalate_alert(self, alert_id: str, reason: Optional[str] = None) -> Optional[Alert]:
        """
        Escalate an alert to higher priority.

        Args:
            alert_id: The alert ID to escalate.
            reason: Reason for escalation.

        Returns:
            Updated Alert if found, None otherwise.
        """
        alert = self._alerts.get(alert_id)
        if not alert:
            return None

        if alert.status == AlertStatus.RESOLVED:
            raise ValueError("Cannot escalate a resolved alert.")

        alert.status = AlertStatus.ESCALATED
        alert.metadata["escalation_reason"] = reason or "Manual escalation"
        alert.metadata["escalated_at"] = datetime.utcnow().isoformat()

        # Auto-bump severity if possible
        severity_order = [Severity.INFO, Severity.LOW, Severity.MEDIUM, Severity.HIGH, Severity.CRITICAL]
        idx = severity_order.index(alert.severity)
        if idx < len(severity_order) - 1:
            alert.severity = severity_order[idx + 1]

        logger.warning(f"Alert escalated: {alert_id} -> {alert.severity.value}")
        return alert

    # ------------------------------------------------------------------
    # Query operations
    # ------------------------------------------------------------------

    def get_alert(self, alert_id: str) -> Optional[Alert]:
        """Get a specific alert by ID."""
        return self._alerts.get(alert_id)

    def get_active_alerts(
        self,
        severity: Optional[Severity] = None,
        source: Optional[str] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Alert]:
        """
        Get active (non-resolved) alerts with optional filtering.

        Args:
            severity: Filter by severity level.
            source: Filter by alert source.
            limit: Maximum number of results.
            offset: Pagination offset.

        Returns:
            List of matching Alert objects, newest first.
        """
        alerts = [
            a for a in self._alerts.values()
            if a.status in (AlertStatus.ACTIVE, AlertStatus.ACKNOWLEDGED, AlertStatus.ESCALATED)
        ]

        if severity:
            alerts = [a for a in alerts if a.severity == severity]
        if source:
            alerts = [a for a in alerts if a.source == source]

        alerts.sort(key=lambda a: a.timestamp, reverse=True)
        return alerts[offset:offset + limit]

    def get_all_alerts(
        self,
        status: Optional[AlertStatus] = None,
        severity: Optional[Severity] = None,
        limit: int = 100,
        offset: int = 0,
    ) -> list[Alert]:
        """
        Get all alerts with optional filtering (including resolved).

        Args:
            status: Filter by alert status.
            severity: Filter by severity level.
            limit: Maximum number of results.
            offset: Pagination offset.

        Returns:
            List of matching Alert objects, newest first.
        """
        alerts = list(self._alerts.values())

        if status:
            alerts = [a for a in alerts if a.status == status]
        if severity:
            alerts = [a for a in alerts if a.severity == severity]

        alerts.sort(key=lambda a: a.timestamp, reverse=True)
        return alerts[offset:offset + limit]

    def get_alert_stats(self) -> dict[str, int]:
        """
        Get alert statistics summary.

        Returns:
            Dict with counts by status and severity.
        """
        stats: dict[str, int] = {
            "total": len(self._alerts),
            "active": 0,
            "acknowledged": 0,
            "escalated": 0,
            "resolved": 0,
            "critical": 0,
            "high": 0,
            "medium": 0,
            "low": 0,
            "info": 0,
        }
        for alert in self._alerts.values():
            stats[alert.status.value] = stats.get(alert.status.value, 0) + 1
            stats[alert.severity.value] = stats.get(alert.severity.value, 0) + 1
        return stats

    def delete_alert(self, alert_id: str) -> bool:
        """
        Delete an alert (use with caution).

        Args:
            alert_id: The alert ID to delete.

        Returns:
            True if deleted, False if not found.
        """
        if alert_id in self._alerts:
            del self._alerts[alert_id]
            logger.info(f"Alert deleted: {alert_id}")
            return True
        return False

    def bulk_create_from_threats(self, threats: list) -> list[Alert]:
        """
        Create alerts from a list of Threat objects.

        Args:
            threats: List of Threat objects to create alerts for.

        Returns:
            List of created Alert objects.
        """
        alerts: list[Alert] = []
        for threat in threats:
            alert = self.create_alert(
                title=f"[{threat.threat_type.value.upper()}] {threat.description[:80]}",
                description=threat.description,
                severity=threat.severity,
                source="threat_detector",
                threat_id=threat.id,
                tags=[threat.threat_type.value],
                metadata={
                    "source_ip": threat.source_ip,
                    "confidence": threat.confidence,
                    "mitre_tactic": threat.mitre_tactic,
                    "mitre_technique": threat.mitre_technique,
                },
            )
            alerts.append(alert)
        return alerts
