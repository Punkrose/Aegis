"""
Aegis Mock Data Generator
=========================

Generates realistic mock data for demo mode, development, and testing.
Produces security threats, alerts, system metrics, and incidents that
mirror real-world SOC scenarios.
"""

from __future__ import annotations

import random
import uuid
from datetime import datetime, timedelta
from typing import Any

from aegis.models.threat import (
    Alert,
    AlertStatus,
    AnomalyReport,
    IncidentPhase,
    SecurityIncident,
    Severity,
    SystemMetric,
    Threat,
    ThreatType,
)

# ---------------------------------------------------------------------------
# Realistic data pools
# ---------------------------------------------------------------------------

_ATTACKER_IPS = [
    "103.21.244.0", "103.22.200.0", "103.31.4.0", "104.16.0.0",
    "185.220.101.0", "192.42.116.0", "91.134.203.0", "45.155.205.0",
    "162.247.74.0", "198.98.57.0", "176.111.174.0", "23.129.64.0",
    "154.35.175.0", "199.249.230.0", "141.101.69.0", "172.64.0.0",
    "51.15.43.0", "62.210.105.0", "89.248.167.0", "185.56.83.0",
]

_TARGET_PATHS = [
    "/api/v1/users", "/admin/dashboard", "/login", "/api/auth/token",
    "/wp-login.php", "/phpmyadmin/", "/api/v1/orders", "/graphql",
    "/search?q=", "/upload", "/api/v1/payments", "/.env",
    "/actuator/health", "/debug/vars", "/server-status", "/api/v1/data",
    "/register", "/api/v1/files", "/swagger.json", "/.git/config",
]

_USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64; rv:109.0) Gecko/20100101 Firefox/115.0",
    "sqlmap/1.7.10 (https://sqlmap.org)",
    "Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)",
    "curl/8.1.2", "python-requests/2.31.0",
    "nikto/2.5.0", "Hydra/9.5",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X)",
]

_THREAT_DESCRIPTIONS = {
    ThreatType.SQL_INJECTION: [
        "SQL injection attempt detected in search parameter",
        "Union-based SQLi targeting user authentication endpoint",
        "Blind SQL injection probing order lookup functionality",
        "Time-based SQL injection attack on login form",
    ],
    ThreatType.XSS: [
        "Reflected XSS attempt in search query parameter",
        "Stored XSS payload detected in comment submission",
        "DOM-based XSS targeting client-side template rendering",
        "XSS via SVG file upload with embedded JavaScript",
    ],
    ThreatType.BRUTE_FORCE: [
        "Brute force attack against admin login endpoint",
        "Credential stuffing attack on user authentication",
        "Password spray targeting multiple accounts",
        "Dictionary attack on SSH service",
    ],
    ThreatType.DDOS: [
        "Volumetric HTTP flood from botnet",
        "SYN flood targeting application server",
        "Slowloris attack on web server connections",
        "Amplification attack via DNS reflection",
    ],
    ThreatType.PATH_TRAVERSAL: [
        "Directory traversal attempting to read /etc/passwd",
        "Path traversal via encoded sequences in file parameter",
        "File inclusion attack targeting server configuration",
        "Zip slip vulnerability exploitation attempt",
    ],
    ThreatType.COMMAND_INJECTION: [
        "OS command injection in ping diagnostic tool",
        "Shell metacharacter injection in filename parameter",
        "Reverse shell payload in system command field",
        "Command injection via backtick execution in form input",
    ],
    ThreatType.RECONNAISSANCE: [
        "Scanning for exposed configuration files",
        "Probing for common admin interfaces",
        "Directory enumeration targeting API documentation",
        "Information gathering via exposed .env and .git endpoints",
    ],
    ThreatType.MALWARE: [
        "Malicious file upload containing webshell",
        "Known malware hash detected in file transfer",
        "C2 communication pattern detected in outbound traffic",
        "Cryptominer payload identified in server process",
    ],
    ThreatType.PRIVILEGE_ESCALATION: [
        "Vertical privilege escalation via IDOR vulnerability",
        "Horizontal privilege escalation in admin panel",
        "Token manipulation for elevated access",
        "Privilege escalation through JWT algorithm confusion",
    ],
    ThreatType.DATA_EXFILTRATION: [
        "Unusual outbound data transfer to external IP",
        "Database dump detected in outbound traffic",
        "Large file exfiltration via DNS tunneling",
        "Sensitive data leak through unencrypted API response",
    ],
}

_HOSTNAMES = ["web-prod-01", "web-prod-02", "api-prod-01", "db-prod-01", "cache-prod-01", "lb-prod-01"]


# ---------------------------------------------------------------------------
# Generator functions
# ---------------------------------------------------------------------------

def generate_mock_threats(count: int = 25, hours_back: int = 24) -> list[Threat]:
    """
    Generate realistic mock security threats.

    Args:
        count: Number of threats to generate.
        hours_back: Time range in hours to spread threats across.

    Returns:
        List of Threat objects with realistic data.
    """
    now = datetime.utcnow()
    threats: list[Threat] = []

    threat_types = list(ThreatType)
    threat_types.remove(ThreatType.UNKNOWN)

    severity_weights = {
        Severity.CRITICAL: 0.15,
        Severity.HIGH: 0.30,
        Severity.MEDIUM: 0.30,
        Severity.LOW: 0.15,
        Severity.INFO: 0.10,
    }
    severities = list(severity_weights.keys())
    weights = list(severity_weights.values())

    for _ in range(count):
        threat_type = random.choice(threat_types)
        severity = random.choices(severities, weights=weights, k=1)[0]
        descriptions = _THREAT_DESCRIPTIONS.get(threat_type, [f"{threat_type.value} activity detected"])
        description = random.choice(descriptions)

        indicator_pool = [
            f"Pattern match: {random.choice(_TARGET_PATHS)}",
            f"Source: {random.choice(_ATTACKER_IPS)}",
            f"Frequency: {random.randint(5, 500)} events",
            f"User-Agent: {random.choice(_USER_AGENTS)}",
        ]

        threats.append(Threat(
            timestamp=now - timedelta(hours=random.uniform(0, hours_back)),
            threat_type=threat_type,
            severity=severity,
            source_ip=random.choice(_ATTACKER_IPS),
            target=random.choice(_TARGET_PATHS),
            description=description,
            indicators=random.sample(indicator_pool, k=random.randint(1, 3)),
            confidence=round(random.uniform(0.4, 0.99), 2),
            mitre_tactic=random.choice(["Initial Access", "Execution", "Persistence", "Discovery", "Impact", "Credential Access"]),
            mitre_technique=f"T{random.randint(1000, 1600)}",
            recommended_action=f"Investigate and block source IP, review affected endpoint {random.choice(_TARGET_PATHS)}",
        ))

    return sorted(threats, key=lambda t: t.timestamp, reverse=True)


def generate_mock_alerts(count: int = 20, hours_back: int = 24) -> list[Alert]:
    """
    Generate realistic mock security alerts.

    Args:
        count: Number of alerts to generate.
        hours_back: Time range in hours to spread alerts across.

    Returns:
        List of Alert objects with realistic data.
    """
    now = datetime.utcnow()
    alerts: list[Alert] = []

    alert_templates = [
        ("Critical: Database Under SQL Attack", Severity.CRITICAL, "threat_detector"),
        ("DDoS Mitigation Triggered", Severity.CRITICAL, "waf"),
        ("Multiple Failed Login Attempts", Severity.HIGH, "auth_service"),
        ("Suspicious File Upload Blocked", Severity.HIGH, "file_scanner"),
        ("Anomalous Network Traffic Pattern", Severity.MEDIUM, "network_monitor"),
        ("CPU Threshold Exceeded on Production Server", Severity.HIGH, "infrastructure"),
        ("Potential Data Exfiltration Detected", Severity.CRITICAL, "dlp"),
        ("XSS Payload in User Comments", Severity.MEDIUM, "waf"),
        ("Unauthorized Admin Panel Access Attempt", Severity.HIGH, "auth_service"),
        ("Memory Usage Critical on API Server", Severity.HIGH, "infrastructure"),
        ("Port Scan Detected from External IP", Severity.LOW, "ids"),
        ("SSL Certificate Expiring in 7 Days", Severity.LOW, "certificate_monitor"),
        ("Brute Force Attack on SSH", Severity.HIGH, "ssh_monitor"),
        ("Outdated Software Version Detected", Severity.INFO, "vulnerability_scanner"),
        ("Unusual Login Location Detected", Severity.MEDIUM, "geo_monitor"),
        ("Firewall Rule Breach Attempt", Severity.HIGH, "firewall"),
        ("DNS Exfiltration Pattern Detected", Severity.CRITICAL, "dns_monitor"),
        ("Ransomware-like Behavior Observed", Severity.CRITICAL, "endpoint_protection"),
        ("API Rate Limit Exceeded", Severity.MEDIUM, "api_gateway"),
        ("Configuration Drift Detected", Severity.LOW, "compliance"),
    ]

    status_weights = {
        AlertStatus.ACTIVE: 0.40,
        AlertStatus.ACKNOWLEDGED: 0.25,
        AlertStatus.RESOLVED: 0.25,
        AlertStatus.ESCALATED: 0.10,
    }
    statuses = list(status_weights.keys())
    s_weights = list(status_weights.values())

    for i in range(min(count, len(alert_templates) * 3)):
        template = alert_templates[i % len(alert_templates)]
        title, severity, source = template

        status = random.choices(statuses, weights=s_weights, k=1)[0]
        created_at = now - timedelta(hours=random.uniform(0, hours_back))

        alert = Alert(
            id=str(uuid.uuid4()),
            timestamp=created_at,
            title=title,
            description=f"{title}. Detailed analysis indicates potential security impact. Investigation recommended.",
            severity=severity,
            status=status,
            source=source,
            tags=random.sample(["automated", "manual", "ai-detected", "critical-infra", "production"], k=random.randint(1, 3)),
        )

        if status in (AlertStatus.ACKNOWLEDGED, AlertStatus.RESOLVED):
            alert.acknowledged_at = created_at + timedelta(minutes=random.randint(5, 120))
            alert.assigned_to = random.choice(["analyst_john", "analyst_jane", "analyst_alex", "soc_team_lead"])
        if status == AlertStatus.RESOLVED:
            alert.resolved_at = alert.acknowledged_at + timedelta(minutes=random.randint(15, 240))

        alerts.append(alert)

    return sorted(alerts, key=lambda a: a.timestamp, reverse=True)


def generate_mock_metrics(count: int = 50, hours_back: int = 6) -> list[SystemMetric]:
    """
    Generate realistic mock system metrics with natural variation and occasional spikes.

    Args:
        count: Number of metric snapshots to generate.
        hours_back: Time range in hours.

    Returns:
        List of SystemMetric objects with realistic patterns.
    """
    now = datetime.utcnow()
    metrics: list[SystemMetric] = []

    for i in range(count):
        timestamp = now - timedelta(hours=hours_back * (count - i) / count)
        hostname = random.choice(_HOSTNAMES)

        # Base values with natural variation
        base_cpu = random.uniform(20, 60)
        base_memory = random.uniform(40, 75)

        # Inject occasional spikes
        if random.random() < 0.08:
            base_cpu = random.uniform(90, 99)
        if random.random() < 0.05:
            base_memory = random.uniform(92, 99)

        # Network bytes with increasing trend
        time_factor = i / count
        bytes_sent = int(random.uniform(1e6, 5e6) * (1 + time_factor))
        bytes_recv = int(random.uniform(2e8, 8e8) * (1 + time_factor))

        # Occasional network spikes
        if random.random() < 0.05:
            bytes_sent *= random.randint(5, 20)
            bytes_recv *= random.randint(5, 20)

        load_base = random.uniform(0.5, 3.0)
        if base_cpu > 90:
            load_base = random.uniform(4.0, 12.0)

        metrics.append(SystemMetric(
            timestamp=timestamp,
            hostname=hostname,
            cpu_percent=round(base_cpu, 1),
            memory_percent=round(base_memory, 1),
            memory_used_mb=round(base_memory * 32.0, 1),  # Assuming 32GB
            memory_total_mb=32768.0,
            disk_percent=round(random.uniform(45, 85), 1),
            network_bytes_sent=bytes_sent,
            network_bytes_recv=bytes_recv,
            network_connections=random.randint(50, 500),
            load_average_1m=round(load_base, 2),
            load_average_5m=round(load_base * random.uniform(0.8, 1.1), 2),
            load_average_15m=round(load_base * random.uniform(0.7, 1.0), 2),
            process_count=random.randint(80, 300),
        ))

    return sorted(metrics, key=lambda m: m.timestamp)


def generate_mock_incidents(count: int = 5) -> list[SecurityIncident]:
    """
    Generate realistic mock security incidents with timeline data.

    Args:
        count: Number of incidents to generate.

    Returns:
        List of SecurityIncident objects with rich data.
    """
    now = datetime.utcnow()
    incidents: list[SecurityIncident] = []

    incident_templates = [
        {
            "title": "Coordinated SQL Injection Attack on Payment API",
            "description": "Multiple SQL injection attempts targeting the payment processing API. "
                           "Attackers attempted to extract customer credit card data through union-based "
                           "injection in order lookup endpoints. WAF rules blocked initial attempts but "
                           "attackers adapted payloads.",
            "severity": Severity.CRITICAL,
            "affected_systems": ["api-prod-01", "db-prod-01", "web-prod-01"],
            "tags": ["sql-injection", "payment-system", "data-theft-attempt"],
        },
        {
            "title": "DDoS Attack Against Customer Portal",
            "description": "Distributed denial of service attack originating from a botnet of approximately "
                           "15,000 compromised IoT devices. HTTP flood targeting the customer portal login "
                           "page causing degraded performance and intermittent outages.",
            "severity": Severity.CRITICAL,
            "affected_systems": ["web-prod-01", "web-prod-02", "lb-prod-01"],
            "tags": ["ddos", "botnet", "availability"],
        },
        {
            "title": "Insider Threat - Anomalous Data Access Pattern",
            "description": "Employee account exhibiting unusual data access patterns including bulk export "
                           "of customer records outside normal business hours. Access originated from VPN "
                           "but geolocation inconsistent with employee's known location.",
            "severity": Severity.HIGH,
            "affected_systems": ["api-prod-01", "db-prod-01"],
            "tags": ["insider-threat", "data-exfiltration", "anomalous-access"],
        },
        {
            "title": "Ransomware Containment - Workstation Isolation",
            "description": "Ransomware detected on marketing department workstation. Endpoint protection "
                           "quarantined initial payload but lateral movement attempts detected. Network "
                           "segment isolated pending forensic analysis.",
            "severity": Severity.HIGH,
            "affected_systems": ["ws-marketing-12", "file-server-01"],
            "tags": ["ransomware", "malware", "lateral-movement"],
        },
        {
            "title": "Supply Chain Compromise - Dependency Alert",
            "description": "Critical npm dependency flagged as compromised in latest release. Package "
                           "version 2.4.1 contains obfuscated code performing credential harvesting. "
                           "CI/CD pipeline blocked pending investigation.",
            "severity": Severity.HIGH,
            "affected_systems": ["ci-runner-01", "ci-runner-02"],
            "tags": ["supply-chain", "dependency", "credential-harvesting"],
        },
    ]

    phases = list(IncidentPhase)
    statuses = ["open", "investigating", "contained", "closed"]

    for i in range(min(count, len(incident_templates) * 2)):
        template = incident_templates[i % len(incident_templates)]
        created_at = now - timedelta(days=random.uniform(0, 30), hours=random.uniform(0, 24))

        phase = random.choice(phases)
        status = "open"
        closed_at = None
        resolution = None

        if phase in (IncidentPhase.ERADICATION, IncidentPhase.RECOVERY):
            status = "contained"
        if phase == IncidentPhase.LESSONS_LEARNED:
            status = "closed"
            closed_at = created_at + timedelta(hours=random.randint(4, 72))
            resolution = "Incident resolved. Root cause identified and remediated. Updated detection rules deployed."

        timeline_events: list[dict[str, Any]] = [
            {
                "timestamp": created_at.isoformat(),
                "event": "Incident created",
                "analyst": "automated",
            },
            {
                "timestamp": (created_at + timedelta(minutes=random.randint(5, 30))).isoformat(),
                "event": "Initial triage completed",
                "analyst": random.choice(["analyst_john", "analyst_jane"]),
            },
            {
                "timestamp": (created_at + timedelta(hours=random.randint(1, 4))).isoformat(),
                "event": "Investigation in progress",
                "analyst": random.choice(["analyst_john", "analyst_jane", "analyst_alex"]),
            },
        ]

        incidents.append(SecurityIncident(
            timestamp=created_at,
            title=template["title"],
            description=template["description"],
            severity=template["severity"],
            phase=phase,
            status=status,
            affected_systems=template["affected_systems"],
            assigned_to=random.choice(["analyst_john", "analyst_jane", "analyst_alex", "soc_team_lead"]),
            timeline=timeline_events,
            resolution=resolution,
            closed_at=closed_at,
            tags=template["tags"],
        ))

    return sorted(incidents, key=lambda x: x.timestamp, reverse=True)
