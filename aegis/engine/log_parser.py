"""
Aegis Log Parser
================

Multi-format log parser that normalizes logs from Apache, Nginx, syslog,
and JSON sources into a unified LogEntry model.

Supports:
    - Apache Combined/Combined Log Format (CLF)
    - Nginx access logs
    - Syslog (RFC 3164 / BSD format)
    - JSON structured logs
"""

from __future__ import annotations

import json
import re
from datetime import datetime
from typing import Any, Optional

from dateutil import parser as dateutil_parser

from aegis.models.threat import LogEntry


class LogParser:
    """Parse and normalize logs from multiple sources into a common format."""

    # Apache Combined Log Format regex
    _APACHE_RE = re.compile(
        r'(?P<ip>\S+)\s+'                      # client IP
        r'\S+\s+'                              # ident
        r'(?P<user>\S+)\s+'                    # user
        r'\[(?P<timestamp>[^\]]+)\]\s+'        # timestamp
        r'"(?P<method>\S+)\s+'                 # HTTP method
        r'(?P<path>\S+)\s+'                    # request path
        r'(?P<protocol>[^"]+)"\s+'             # protocol
        r'(?P<status>\d{3})\s+'                # status code
        r'(?P<size>\S+)\s+'                    # response size
        r'"(?P<referer>[^"]*)"\s+'             # referer
        r'"(?P<user_agent>[^"]*)"'             # user agent
    )

    # Nginx default access log format (similar to Apache Combined)
    _NGINX_RE = re.compile(
        r'(?P<ip>\S+)\s+-\s+(?P<user>\S+)\s+'
        r'\[(?P<timestamp>[^\]]+)\]\s+'
        r'"(?P<method>\S+)\s+(?P<path>\S+)\s+\S+"\s+'
        r'(?P<status>\d{3})\s+(?P<size>\d+)\s+'
        r'"(?P<referer>[^"]*)"\s+'
        r'"(?P<user_agent>[^"]*)"'
    )

    # BSD Syslog format: <priority>timestamp hostname app[pid]: message
    _SYSLOG_RE = re.compile(
        r'(?:<(?P<priority>\d+)>)?'
        r'(?P<timestamp>\w{3}\s+\d{1,2}\s+\d{2}:\d{2}:\d{2})\s+'
        r'(?P<hostname>\S+)\s+'
        r'(?P<app>\S+?)(?:\[(?P<pid>\d+)\])?\s*:\s*'
        r'(?P<message>.+)'
    )

    def parse_apache(self, line: str) -> Optional[LogEntry]:
        """
        Parse a single Apache Combined Log Format line.

        Args:
            line: Raw Apache log line.

        Returns:
            LogEntry if parsing succeeds, None otherwise.
        """
        match = self._APACHE_RE.match(line.strip())
        if not match:
            return None

        g = match.groupdict()
        timestamp = self._parse_timestamp(g["timestamp"])

        return LogEntry(
            timestamp=timestamp,
            source="apache",
            ip=g["ip"],
            method=g["method"],
            path=g["path"],
            status=int(g["status"]),
            user_agent=g.get("user_agent"),
            message=line.strip(),
            metadata={
                "size": g.get("size"),
                "referer": g.get("referer"),
                "protocol": g.get("protocol"),
            },
        )

    def parse_nginx(self, line: str) -> Optional[LogEntry]:
        """
        Parse a single Nginx access log line.

        Args:
            line: Raw Nginx log line.

        Returns:
            LogEntry if parsing succeeds, None otherwise.
        """
        match = self._NGINX_RE.match(line.strip())
        if not match:
            return None

        g = match.groupdict()
        timestamp = self._parse_timestamp(g["timestamp"])

        return LogEntry(
            timestamp=timestamp,
            source="nginx",
            ip=g["ip"],
            method=g["method"],
            path=g["path"],
            status=int(g["status"]),
            user_agent=g.get("user_agent"),
            message=line.strip(),
            metadata={
                "size": g.get("size"),
                "referer": g.get("referer"),
            },
        )

    def parse_syslog(self, line: str) -> Optional[LogEntry]:
        """
        Parse a single BSD/RFC 3164 syslog line.

        Args:
            line: Raw syslog line.

        Returns:
            LogEntry if parsing succeeds, None otherwise.
        """
        match = self._SYSLOG_RE.match(line.strip())
        if not match:
            return None

        g = match.groupdict()
        timestamp = self._parse_syslog_timestamp(g["timestamp"])

        return LogEntry(
            timestamp=timestamp,
            source="syslog",
            ip=None,
            message=g.get("message", line.strip()),
            metadata={
                "hostname": g.get("hostname"),
                "app": g.get("app"),
                "pid": g.get("pid"),
                "priority": g.get("priority"),
            },
        )

    def parse_json_log(self, line: str) -> Optional[LogEntry]:
        """
        Parse a JSON-structured log line.

        Expects fields like: timestamp, source/ip/client_ip, method, path/url,
        status/status_code, user_agent, message/msg. Unknown fields go to metadata.

        Args:
            line: Raw JSON log line.

        Returns:
            LogEntry if parsing succeeds, None otherwise.
        """
        try:
            data: dict[str, Any] = json.loads(line.strip())
        except (json.JSONDecodeError, ValueError):
            return None

        # Extract standard fields with fallbacks
        timestamp = self._extract_json_timestamp(data)
        ip = data.get("ip") or data.get("client_ip") or data.get("remote_addr")
        method = data.get("method") or data.get("http_method")
        path = data.get("path") or data.get("url") or data.get("uri")
        status = data.get("status") or data.get("status_code")
        user_agent = data.get("user_agent") or data.get("useragent")
        message = data.get("message") or data.get("msg") or data.get("log") or ""

        # Known fields to exclude from metadata
        known_keys = {
            "timestamp", "time", "ts", "source", "ip", "client_ip", "remote_addr",
            "method", "http_method", "path", "url", "uri", "status", "status_code",
            "user_agent", "useragent", "message", "msg", "log",
        }
        metadata = {k: v for k, v in data.items() if k not in known_keys}

        return LogEntry(
            timestamp=timestamp,
            source=data.get("source", "json"),
            ip=str(ip) if ip else None,
            method=str(method) if method else None,
            path=str(path) if path else None,
            status=int(status) if status else None,
            user_agent=str(user_agent) if user_agent else None,
            message=str(message),
            metadata=metadata,
        )

    def parse_line(self, line: str, source_hint: str = "auto") -> Optional[LogEntry]:
        """
        Auto-detect log format and parse a single line.

        Tries parsers in order: JSON, Apache, Nginx, Syslog.

        Args:
            line: Raw log line.
            source_hint: Preferred parser ('apache', 'nginx', 'syslog', 'json', 'auto').

        Returns:
            LogEntry if any parser succeeds, None otherwise.
        """
        line = line.strip()
        if not line:
            return None

        if source_hint == "apache":
            return self.parse_apache(line)
        elif source_hint == "nginx":
            return self.parse_nginx(line)
        elif source_hint == "syslog":
            return self.parse_syslog(line)
        elif source_hint == "json":
            return self.parse_json_log(line)

        # Auto-detect
        for parser in (self.parse_json_log, self.parse_apache, self.parse_nginx, self.parse_syslog):
            result = parser(line)
            if result is not None:
                return result

        return None

    def parse_lines(self, text: str, source_hint: str = "auto") -> list[LogEntry]:
        """
        Parse multiple log lines from a text block.

        Args:
            text: Multi-line raw log text.
            source_hint: Preferred parser hint.

        Returns:
            List of successfully parsed LogEntry objects.
        """
        entries: list[LogEntry] = []
        for line in text.splitlines():
            entry = self.parse_line(line, source_hint=source_hint)
            if entry is not None:
                entries.append(entry)
        return entries

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _parse_timestamp(self, raw: str) -> datetime:
        """Parse Apache/Nginx timestamp format (e.g., '10/Oct/2023:13:55:36 +0000')."""
        try:
            # Strip timezone offset for strptime, then parse
            clean = re.sub(r'\s*[+-]\d{4}$', '', raw).strip()
            return datetime.strptime(clean, "%d/%b/%Y:%H:%M:%S")
        except ValueError:
            try:
                return dateutil_parser.parse(raw)
            except (ValueError, OverflowError):
                return datetime.utcnow()

    def _parse_syslog_timestamp(self, raw: str) -> datetime:
        """Parse BSD syslog timestamp (e.g., 'Oct 10 13:55:36')."""
        now = datetime.utcnow()
        try:
            ts = datetime.strptime(raw, "%b %d %H:%M:%S")
            return ts.replace(year=now.year)
        except ValueError:
            return now

    def _extract_json_timestamp(self, data: dict[str, Any]) -> datetime:
        """Extract and parse timestamp from JSON log fields."""
        for key in ("timestamp", "time", "ts", "@timestamp"):
            if key in data:
                val = data[key]
                if isinstance(val, (int, float)):
                    # Unix epoch (seconds or milliseconds)
                    from datetime import timezone
                    if val > 1e12:
                        val = val / 1000.0
                    return datetime.fromtimestamp(val, tz=timezone.utc).replace(tzinfo=None)
                if isinstance(val, str):
                    try:
                        return dateutil_parser.parse(val)
                    except (ValueError, OverflowError):
                        pass
        return datetime.utcnow()
