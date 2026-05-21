from aegis.engine.threat_detector import ThreatDetector
from aegis.models.threat import LogEntry, Severity, ThreatType


def test_detects_sql_injection():
    detector = ThreatDetector()
    entry = LogEntry(
        source="nginx",
        ip="203.0.113.10",
        method="GET",
        path="/search?q=' OR 1=1--",
        status=403,
        message="blocked request",
    )
    threats = detector.analyze_logs([entry])
    assert threats
    assert any(t.threat_type == ThreatType.SQL_INJECTION for t in threats)
    assert any(t.severity in {Severity.HIGH, Severity.CRITICAL, Severity.MEDIUM} for t in threats)


def test_low_noise_log_has_no_threats():
    detector = ThreatDetector()
    entry = LogEntry(
        source="app",
        ip="10.0.0.5",
        method="GET",
        path="/health",
        status=200,
        message="ok",
    )
    threats = detector.analyze_logs([entry])
    assert threats == []
