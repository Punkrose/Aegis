"""
Aegis Threat Detector
=====================

AI-powered threat detection engine that combines pattern-matching heuristics
with LLM-based analysis (OpenAI-compatible API) for intelligent threat
classification and severity assessment.

Detection capabilities:
    - SQL Injection (SQLi)
    - Cross-Site Scripting (XSS)
    - Brute-force authentication attacks
    - DDoS / volumetric flooding
    - Path traversal / directory traversal
    - Command injection
    - Port scanning / reconnaissance
    - Malware signatures
    - Privilege escalation attempts
    - Data exfiltration indicators
"""

from __future__ import annotations

import json
import logging
import os
import re
from datetime import datetime
from typing import Any, Optional

import httpx

from aegis.models.threat import LogEntry, Severity, Threat, ThreatType

logger = logging.getLogger("aegis.engine.threat_detector")

# ---------------------------------------------------------------------------
# Attack signature patterns
# ---------------------------------------------------------------------------

SQL_INJECTION_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"(\bunion\b.{0,20}\bselect\b)", re.IGNORECASE),
    re.compile(r"(\bselect\b.{0,30}\bfrom\b.{0,30}\bwhere\b)", re.IGNORECASE),
    re.compile(r"(\'\s*(or|and)\s+[\'\d])", re.IGNORECASE),
    re.compile(r"(;\s*drop\s+table)", re.IGNORECASE),
    re.compile(r"(;\s*(delete|update|insert)\s+)", re.IGNORECASE),
    re.compile(r"(\b(exec|execute)\s*\()", re.IGNORECASE),
    re.compile(r"(--\s*$|/\*|\*/)", re.IGNORECASE),
    re.compile(r"(\'\s*;\s*--)", re.IGNORECASE),
    re.compile(r"(\bwaitfor\b.{0,10}\bdelay\b)", re.IGNORECASE),
    re.compile(r"(\bbenchmark\s*\(|\bsleep\s*\()", re.IGNORECASE),
]

XSS_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"(<script[^>]*>)", re.IGNORECASE),
    re.compile(r"(javascript\s*:)", re.IGNORECASE),
    re.compile(r"(on(load|error|click|mouse|focus|blur|submit|change)\s*=)", re.IGNORECASE),
    re.compile(r"(<\s*img[^>]+onerror)", re.IGNORECASE),
    re.compile(r"(document\.(cookie|domain|write))", re.IGNORECASE),
    re.compile(r"(<\s*iframe[^>]*>)", re.IGNORECASE),
    re.compile(r"(\beval\s*\()", re.IGNORECASE),
    re.compile(r"(<svg[^>]+onload)", re.IGNORECASE),
]

BRUTE_FORCE_INDICATORS: dict[str, Any] = {
    "failed_status_codes": {401, 403},
    "auth_paths": {"/login", "/signin", "/auth", "/admin", "/wp-login.php", "/wp-admin"},
    "threshold": 10,  # attempts within window
}

DDOS_INDICATORS: dict[str, Any] = {
    "request_rate_threshold": 100,  # requests per second from single IP
    "connection_threshold": 500,
    "status_5xx_ratio_threshold": 0.5,
}

PATH_TRAVERSAL_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"(\.\.\/|\.\.\\)", re.IGNORECASE),
    re.compile(r"(%2e%2e%2f|%2e%2e/|\.\.%2f)", re.IGNORECASE),
    re.compile(r"(%252e%252e)", re.IGNORECASE),
    re.compile(r"(/etc/(passwd|shadow|hosts))", re.IGNORECASE),
    re.compile(r"(c:\\(windows|boot\.ini))", re.IGNORECASE),
]

COMMAND_INJECTION_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"(;\s*(ls|cat|whoami|id|uname|ifconfig|netstat|wget|curl)\b)", re.IGNORECASE),
    re.compile(r"(\|\s*(ls|cat|whoami|id|uname|ifconfig|netstat|wget|curl)\b)", re.IGNORECASE),
    re.compile(r"(`[^`]*`)", re.IGNORECASE),
    re.compile(r"(\$\([^)]*\))", re.IGNORECASE),
    re.compile(r"(\bnc\s+-[el])", re.IGNORECASE),
    re.compile(r"(/bin/(ba)?sh)", re.IGNORECASE),
]

RECONNAISSANCE_PATTERNS: list[re.Pattern[str]] = [
    re.compile(r"(\/\.env|\/\.git|\/\.svn|\/wp-config)", re.IGNORECASE),
    re.compile(r"(\/(phpinfo|server-status|server-info))", re.IGNORECASE),
    re.compile(r"(\/(actuator|swagger|graphql|debug))", re.IGNORECASE),
    re.compile(r"(\/(admin|manager|console|cpanel))", re.IGNORECASE),
]


class ThreatDetector:
    """
    AI-powered threat detection engine.

    Combines fast pattern-matching heuristics with optional LLM-based deep
    analysis for superior threat detection and classification.

    Args:
        llm_base_url: Base URL for the OpenAI-compatible LLM API.
        llm_api_key: API key for the LLM service.
        llm_model: Model name to use for threat analysis.
        llm_enabled: Whether to use LLM analysis (requires API access).
    """

    def __init__(
        self,
        llm_base_url: Optional[str] = None,
        llm_api_key: Optional[str] = None,
        llm_model: str = "gpt-4o-mini",
        llm_enabled: bool = True,
    ) -> None:
        self.llm_base_url = llm_base_url or os.getenv("AEGIS_LLM_BASE_URL", "https://api.openai.com/v1")
        self.llm_api_key = llm_api_key or os.getenv("AEGIS_LLM_API_KEY", "")
        self.llm_model = llm_model or os.getenv("AEGIS_LLM_MODEL", "gpt-4o-mini")
        self.llm_enabled = llm_enabled and bool(self.llm_api_key)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def analyze_logs(self, entries: list[LogEntry]) -> list[Threat]:
        """
        Analyze a batch of log entries for threats using pattern matching
        and optional LLM analysis.

        Args:
            entries: Parsed log entries to analyze.

        Returns:
            List of detected Threat objects.
        """
        threats: list[Threat] = []
        threats.extend(self._detect_sql_injection(entries))
        threats.extend(self._detect_xss(entries))
        threats.extend(self._detect_brute_force(entries))
        threats.extend(self._detect_ddos(entries))
        threats.extend(self._detect_path_traversal(entries))
        threats.extend(self._detect_command_injection(entries))
        threats.extend(self._detect_reconnaissance(entries))
        return threats

    def detect_anomalies(self, entries: list[LogEntry]) -> list[dict[str, Any]]:
        """
        Detect anomalous patterns in log entries that don't match known
        attack signatures but exhibit suspicious behavior.

        Args:
            entries: Parsed log entries to analyze.

        Returns:
            List of anomaly description dicts.
        """
        anomalies: list[dict[str, Any]] = []

        # Detect high error rate from single IPs
        ip_errors: dict[str, int] = {}
        ip_total: dict[str, int] = {}
        for entry in entries:
            if entry.ip:
                ip_total[entry.ip] = ip_total.get(entry.ip, 0) + 1
                if entry.status and entry.status >= 400:
                    ip_errors[entry.ip] = ip_errors.get(entry.ip, 0) + 1

        for ip, error_count in ip_errors.items():
            total = ip_total.get(ip, 1)
            ratio = error_count / total
            if ratio > 0.6 and error_count >= 5:
                anomalies.append({
                    "type": "high_error_rate",
                    "ip": ip,
                    "error_count": error_count,
                    "total_requests": total,
                    "error_ratio": round(ratio, 2),
                    "severity": "high" if ratio > 0.8 else "medium",
                    "description": f"IP {ip} has {ratio:.0%} error rate ({error_count}/{total} requests)",
                })

        # Detect unusual user agents
        suspicious_agents = [
            "sqlmap", "nikto", "nmap", "masscan", "burp", "hydra",
            "metasploit", "dirbuster", "gobuster", "wfuzz", "curl", "wget",
        ]
        for entry in entries:
            if entry.user_agent:
                ua_lower = entry.user_agent.lower()
                for agent in suspicious_agents:
                    if agent in ua_lower:
                        anomalies.append({
                            "type": "suspicious_user_agent",
                            "ip": entry.ip,
                            "user_agent": entry.user_agent,
                            "tool": agent,
                            "severity": "medium",
                            "description": f"Suspicious user agent detected: {entry.user_agent}",
                        })
                        break

        # Detect unusual time patterns (requests at odd hours)
        for entry in entries:
            if entry.timestamp and entry.timestamp.hour in (1, 2, 3, 4):
                if entry.status and entry.status >= 400:
                    anomalies.append({
                        "type": "off_hours_activity",
                        "ip": entry.ip,
                        "timestamp": entry.timestamp.isoformat(),
                        "severity": "low",
                        "description": f"Suspicious activity from {entry.ip} at {entry.timestamp.strftime('%H:%M')}",
                    })

        return anomalies

    def classify_severity(self, threat_type: ThreatType, context: dict[str, Any] | None = None) -> Severity:
        """
        Classify the severity of a threat based on type and context.

        Args:
            threat_type: The detected threat type.
            context: Additional context (volume, target sensitivity, etc.).

        Returns:
            Classified Severity level.
        """
        ctx = context or {}

        # Base severity mapping
        base_severity: dict[ThreatType, Severity] = {
            ThreatType.SQL_INJECTION: Severity.HIGH,
            ThreatType.XSS: Severity.MEDIUM,
            ThreatType.BRUTE_FORCE: Severity.HIGH,
            ThreatType.DDOS: Severity.CRITICAL,
            ThreatType.MALWARE: Severity.CRITICAL,
            ThreatType.PHISHING: Severity.HIGH,
            ThreatType.PRIVILEGE_ESCALATION: Severity.CRITICAL,
            ThreatType.DATA_EXFILTRATION: Severity.CRITICAL,
            ThreatType.UNAUTHORIZED_ACCESS: Severity.HIGH,
            ThreatType.SUSPICIOUS_ACTIVITY: Severity.LOW,
            ThreatType.PORT_SCAN: Severity.LOW,
            ThreatType.COMMAND_INJECTION: Severity.CRITICAL,
            ThreatType.PATH_TRAVERSAL: Severity.HIGH,
            ThreatType.RECONNAISSANCE: Severity.LOW,
            ThreatType.UNKNOWN: Severity.MEDIUM,
        }

        severity = base_severity.get(threat_type, Severity.MEDIUM)

        # Escalate based on context
        volume = ctx.get("volume", 1)
        if volume > 100 and severity in (Severity.LOW, Severity.MEDIUM):
            severity = Severity.HIGH

        if ctx.get("target_is_critical"):
            if severity == Severity.MEDIUM:
                severity = Severity.HIGH
            elif severity == Severity.LOW:
                severity = Severity.MEDIUM

        return severity

    async def analyze_with_llm(self, entries: list[LogEntry]) -> list[Threat]:
        """
        Use LLM analysis for deeper threat detection on log entries.
        Sends a batch to the LLM and asks it to identify threats.

        Args:
            entries: Log entries to analyze.

        Returns:
            List of LLM-identified threats.
        """
        if not self.llm_enabled or not entries:
            return []

        log_text = "\n".join(
            f"[{e.timestamp}] {e.ip or 'N/A'} {e.method or ''} {e.path or ''} "
            f"{e.status or ''} UA={e.user_agent or 'N/A'} | {e.message[:200]}"
            for e in entries[:50]  # Limit batch size for LLM context
        )

        prompt = f"""Analyze the following security logs and identify any threats or suspicious activity.
For each threat found, provide a JSON array with objects containing:
- threat_type: one of [sql_injection, xss, brute_force, ddos, malware, phishing, privilege_escalation, data_exfiltration, unauthorized_access, suspicious_activity, port_scan, command_injection, path_traversal, reconnaissance, unknown]
- severity: one of [critical, high, medium, low, info]
- source_ip: attacker IP if identifiable
- description: brief threat description
- confidence: 0.0-1.0
- indicators: list of evidence strings

Respond ONLY with a JSON array. If no threats found, return [].

LOGS:
{log_text}"""

        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    f"{self.llm_base_url}/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.llm_api_key}",
                        "Content-Type": "application/json",
                    },
                    json={
                        "model": self.llm_model,
                        "messages": [
                            {"role": "system", "content": "You are a cybersecurity threat analyst. Analyze logs and identify security threats. Respond only in JSON."},
                            {"role": "user", "content": prompt},
                        ],
                        "temperature": 0.1,
                        "max_tokens": 2000,
                    },
                )
                response.raise_for_status()
                data = response.json()
                content = data["choices"][0]["message"]["content"]

                # Parse LLM response
                content = content.strip()
                if content.startswith("```"):
                    content = re.sub(r"^```(?:json)?\s*", "", content)
                    content = re.sub(r"\s*```$", "", content)

                findings = json.loads(content)
                if not isinstance(findings, list):
                    return []

                threats: list[Threat] = []
                for finding in findings:
                    try:
                        threat_type = ThreatType(finding.get("threat_type", "unknown"))
                    except ValueError:
                        threat_type = ThreatType.UNKNOWN

                    try:
                        severity = Severity(finding.get("severity", "medium"))
                    except ValueError:
                        severity = Severity.MEDIUM

                    threats.append(Threat(
                        threat_type=threat_type,
                        severity=severity,
                        source_ip=finding.get("source_ip"),
                        description=finding.get("description", "LLM-detected threat"),
                        indicators=finding.get("indicators", []),
                        confidence=float(finding.get("confidence", 0.5)),
                    ))

                return threats

        except Exception as e:
            logger.warning(f"LLM analysis failed: {e}")
            return []

    # ------------------------------------------------------------------
    # Private detection methods
    # ------------------------------------------------------------------

    def _detect_sql_injection(self, entries: list[LogEntry]) -> list[Threat]:
        """Detect SQL injection attempts in log entries."""
        threats: list[Threat] = []
        for entry in entries:
            payload = f"{entry.path or ''} {entry.message}"
            indicators: list[str] = []
            for pattern in SQL_INJECTION_PATTERNS:
                match = pattern.search(payload)
                if match:
                    indicators.append(match.group(0))

            if indicators:
                threats.append(Threat(
                    threat_type=ThreatType.SQL_INJECTION,
                    severity=self.classify_severity(ThreatType.SQL_INJECTION),
                    source_ip=entry.ip,
                    target=entry.path,
                    description=f"SQL injection attempt detected from {entry.ip or 'unknown'} targeting {entry.path or 'unknown endpoint'}",
                    indicators=indicators,
                    log_entries=[entry.id],
                    confidence=min(0.5 + 0.15 * len(indicators), 0.95),
                    mitre_tactic="Initial Access",
                    mitre_technique="T1190",
                    recommended_action="Block source IP, review WAF rules, audit database access",
                ))
        return threats

    def _detect_xss(self, entries: list[LogEntry]) -> list[Threat]:
        """Detect Cross-Site Scripting (XSS) attempts."""
        threats: list[Threat] = []
        for entry in entries:
            payload = f"{entry.path or ''} {entry.message}"
            indicators: list[str] = []
            for pattern in XSS_PATTERNS:
                match = pattern.search(payload)
                if match:
                    indicators.append(match.group(0))

            if indicators:
                threats.append(Threat(
                    threat_type=ThreatType.XSS,
                    severity=self.classify_severity(ThreatType.XSS),
                    source_ip=entry.ip,
                    target=entry.path,
                    description=f"XSS attempt detected from {entry.ip or 'unknown'}",
                    indicators=indicators,
                    log_entries=[entry.id],
                    confidence=min(0.5 + 0.1 * len(indicators), 0.9),
                    mitre_tactic="Initial Access",
                    mitre_technique="T1189",
                    recommended_action="Sanitize user input, deploy CSP headers, review output encoding",
                ))
        return threats

    def _detect_brute_force(self, entries: list[LogEntry]) -> list[Threat]:
        """Detect brute-force authentication attempts."""
        threats: list[Threat] = []
        ip_attempts: dict[str, list[LogEntry]] = {}

        for entry in entries:
            if (
                entry.status in BRUTE_FORCE_INDICATORS["failed_status_codes"]
                and entry.path
                and any(auth_path in entry.path.lower() for auth_path in BRUTE_FORCE_INDICATORS["auth_paths"])
            ):
                if entry.ip:
                    ip_attempts.setdefault(entry.ip, []).append(entry)

        for ip, attempts in ip_attempts.items():
            if len(attempts) >= BRUTE_FORCE_INDICATORS["threshold"]:
                paths = list({e.path for e in attempts if e.path})
                threats.append(Threat(
                    threat_type=ThreatType.BRUTE_FORCE,
                    severity=self.classify_severity(
                        ThreatType.BRUTE_FORCE,
                        context={"volume": len(attempts)},
                    ),
                    source_ip=ip,
                    target=", ".join(paths[:3]),
                    description=f"Brute force attack: {len(attempts)} failed login attempts from {ip}",
                    indicators=[f"{len(attempts)} failed auth requests", f"targets: {', '.join(paths[:3])}"],
                    log_entries=[e.id for e in attempts[:10]],
                    confidence=min(0.6 + 0.02 * len(attempts), 0.99),
                    mitre_tactic="Credential Access",
                    mitre_technique="T1110",
                    recommended_action="Implement account lockout, enable MFA, block source IP",
                ))

        return threats

    def _detect_ddos(self, entries: list[LogEntry]) -> list[Threat]:
        """Detect potential DDoS patterns from high request volumes."""
        threats: list[Threat] = []
        ip_counts: dict[str, int] = {}
        ip_5xx: dict[str, int] = {}

        for entry in entries:
            if entry.ip:
                ip_counts[entry.ip] = ip_counts.get(entry.ip, 0) + 1
                if entry.status and entry.status >= 500:
                    ip_5xx[entry.ip] = ip_5xx.get(entry.ip, 0) + 1

        for ip, count in ip_counts.items():
            if count >= DDOS_INDICATORS["request_rate_threshold"]:
                error_count = ip_5xx.get(ip, 0)
                error_ratio = error_count / count if count else 0
                indicators = [f"{count} requests in analysis window"]
                if error_ratio > DDOS_INDICATORS["status_5xx_ratio_threshold"]:
                    indicators.append(f"{error_ratio:.0%} server error rate")

                threats.append(Threat(
                    threat_type=ThreatType.DDOS,
                    severity=self.classify_severity(
                        ThreatType.DDOS,
                        context={"volume": count},
                    ),
                    source_ip=ip,
                    description=f"Potential DDoS: {count} requests from {ip} (error ratio: {error_ratio:.0%})",
                    indicators=indicators,
                    log_entries=[],
                    confidence=min(0.5 + 0.01 * count, 0.95),
                    mitre_tactic="Impact",
                    mitre_technique="T1498",
                    recommended_action="Enable rate limiting, activate DDoS mitigation, contact upstream provider",
                ))

        return threats

    def _detect_path_traversal(self, entries: list[LogEntry]) -> list[Threat]:
        """Detect path/directory traversal attempts."""
        threats: list[Threat] = []
        for entry in entries:
            payload = f"{entry.path or ''} {entry.message}"
            indicators: list[str] = []
            for pattern in PATH_TRAVERSAL_PATTERNS:
                match = pattern.search(payload)
                if match:
                    indicators.append(match.group(0))

            if indicators:
                threats.append(Threat(
                    threat_type=ThreatType.PATH_TRAVERSAL,
                    severity=self.classify_severity(ThreatType.PATH_TRAVERSAL),
                    source_ip=entry.ip,
                    target=entry.path,
                    description=f"Path traversal attempt from {entry.ip or 'unknown'} targeting {entry.path or 'unknown'}",
                    indicators=indicators,
                    log_entries=[entry.id],
                    confidence=min(0.6 + 0.15 * len(indicators), 0.95),
                    mitre_tactic="Discovery",
                    mitre_technique="T1083",
                    recommended_action="Validate and sanitize file paths, use chroot/jail, deploy WAF rules",
                ))
        return threats

    def _detect_command_injection(self, entries: list[LogEntry]) -> list[Threat]:
        """Detect OS command injection attempts."""
        threats: list[Threat] = []
        for entry in entries:
            payload = f"{entry.path or ''} {entry.message}"
            indicators: list[str] = []
            for pattern in COMMAND_INJECTION_PATTERNS:
                match = pattern.search(payload)
                if match:
                    indicators.append(match.group(0))

            if indicators:
                threats.append(Threat(
                    threat_type=ThreatType.COMMAND_INJECTION,
                    severity=self.classify_severity(ThreatType.COMMAND_INJECTION),
                    source_ip=entry.ip,
                    target=entry.path,
                    description=f"Command injection attempt from {entry.ip or 'unknown'}",
                    indicators=indicators,
                    log_entries=[entry.id],
                    confidence=min(0.5 + 0.12 * len(indicators), 0.9),
                    mitre_tactic="Execution",
                    mitre_technique="T1059",
                    recommended_action="Use parameterized commands, implement input validation, sandbox execution",
                ))
        return threats

    def _detect_reconnaissance(self, entries: list[LogEntry]) -> list[Threat]:
        """Detect reconnaissance / information gathering probes."""
        threats: list[Threat] = []
        ip_probes: dict[str, list[str]] = {}

        for entry in entries:
            if not entry.path:
                continue
            for pattern in RECONNAISSANCE_PATTERNS:
                if pattern.search(entry.path):
                    if entry.ip:
                        ip_probes.setdefault(entry.ip, []).append(entry.path)
                    break

        for ip, paths in ip_probes.items():
            unique_paths = list(set(paths))
            if len(unique_paths) >= 2:
                threats.append(Threat(
                    threat_type=ThreatType.RECONNAISSANCE,
                    severity=self.classify_severity(
                        ThreatType.RECONNAISSANCE,
                        context={"volume": len(unique_paths)},
                    ),
                    source_ip=ip,
                    description=f"Reconnaissance activity: {len(unique_paths)} sensitive paths probed by {ip}",
                    indicators=[f"Probed: {p}" for p in unique_paths[:5]],
                    confidence=min(0.5 + 0.1 * len(unique_paths), 0.9),
                    mitre_tactic="Reconnaissance",
                    mitre_technique="T1595",
                    recommended_action="Block IP, review exposed endpoints, harden server configuration",
                ))
        return threats
