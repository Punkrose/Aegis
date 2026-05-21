"""
Aegis AI Security Operations Center (SOC)
==========================================

An intelligent, AI-powered security monitoring and threat detection platform.
Aegis provides real-time log analysis, anomaly detection, alert management,
and incident response capabilities through a modern REST API.

Modules:
    engine  - Core security analysis engines (threat detection, log parsing, anomaly detection, alert management)
    models  - Pydantic data models and enumerations
    api     - FastAPI REST API server
    utils   - Utility functions including mock data generation
"""

__version__ = "0.1.0"
__author__ = "Aegis Security Team"
__license__ = "MIT"

from aegis.engine.threat_detector import ThreatDetector
from aegis.engine.log_parser import LogParser
from aegis.engine.anomaly_detector import AnomalyDetector
from aegis.engine.alert_manager import AlertManager

__all__ = [
    "ThreatDetector",
    "LogParser",
    "AnomalyDetector",
    "AlertManager",
]
