"""
Aegis Anomaly Detector
======================

Statistical anomaly detection engine for system metrics and behavior analysis.
Uses z-score analysis, moving averages, and threshold-based detection to
identify unusual patterns in CPU, memory, network, and application metrics.
"""

from __future__ import annotations

import logging
from datetime import datetime
from typing import Any, Optional

import numpy as np

from aegis.models.threat import AnomalyReport, Severity, SystemMetric

logger = logging.getLogger("aegis.engine.anomaly_detector")


class AnomalyDetector:
    """
    Statistical anomaly detector for system metrics.

    Uses z-score and moving average analysis to identify unusual patterns
    in CPU usage, memory consumption, network activity, and general behavior.

    Args:
        zscore_threshold: Z-score threshold for anomaly detection (default: 2.5).
        window_size: Window size for moving average calculations (default: 10).
        cpu_spike_threshold: CPU usage percentage threshold for spike detection (default: 90.0).
        memory_leak_growth_rate: Minimum growth rate per interval to flag memory leak (default: 2.0%).
        network_spike_multiplier: Multiplier over mean for network anomaly (default: 3.0).
    """

    def __init__(
        self,
        zscore_threshold: float = 2.5,
        window_size: int = 10,
        cpu_spike_threshold: float = 90.0,
        memory_leak_growth_rate: float = 2.0,
        network_spike_multiplier: float = 3.0,
    ) -> None:
        self.zscore_threshold = zscore_threshold
        self.window_size = window_size
        self.cpu_spike_threshold = cpu_spike_threshold
        self.memory_leak_growth_rate = memory_leak_growth_rate
        self.network_spike_multiplier = network_spike_multiplier

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def detect_cpu_spikes(
        self,
        metrics: list[SystemMetric],
        threshold: Optional[float] = None,
    ) -> list[AnomalyReport]:
        """
        Detect CPU usage spikes using z-score analysis.

        Args:
            metrics: Time-series of system metrics.
            threshold: Override CPU spike threshold.

        Returns:
            List of AnomalyReport objects for detected CPU spikes.
        """
        threshold = threshold or self.cpu_spike_threshold
        if not metrics:
            return []

        cpu_values = np.array([m.cpu_percent for m in metrics], dtype=np.float64)
        reports: list[AnomalyReport] = []

        # Absolute threshold detection
        for i, metric in enumerate(metrics):
            if metric.cpu_percent >= threshold:
                reports.append(AnomalyReport(
                    timestamp=metric.timestamp,
                    anomaly_type="cpu_spike",
                    severity=Severity.CRITICAL if metric.cpu_percent >= 95 else Severity.HIGH,
                    metric_name="cpu_percent",
                    expected_value=threshold,
                    observed_value=metric.cpu_percent,
                    description=f"CPU spike detected on {metric.hostname}: {metric.cpu_percent:.1f}% (threshold: {threshold}%)",
                ))

        # Z-score based detection for relative anomalies
        if len(cpu_values) >= self.window_size:
            mean = np.mean(cpu_values)
            std = np.std(cpu_values)
            if std > 0:
                zscores = (cpu_values - mean) / std
                for i, z in enumerate(zscores):
                    if abs(z) > self.zscore_threshold and metrics[i].cpu_percent < threshold:
                        reports.append(AnomalyReport(
                            timestamp=metrics[i].timestamp,
                            anomaly_type="cpu_anomaly",
                            severity=Severity.MEDIUM,
                            metric_name="cpu_percent",
                            expected_value=float(mean),
                            observed_value=metrics[i].cpu_percent,
                            z_score=float(z),
                            description=(
                                f"Statistical CPU anomaly on {metrics[i].hostname}: "
                                f"{metrics[i].cpu_percent:.1f}% (z-score: {z:.2f}, mean: {mean:.1f}%)"
                            ),
                        ))

        # Deduplicate by timestamp
        seen: set[str] = set()
        unique: list[AnomalyReport] = []
        for r in reports:
            key = f"{r.timestamp.isoformat()}_{r.anomaly_type}"
            if key not in seen:
                seen.add(key)
                unique.append(r)

        return unique

    def detect_memory_leaks(
        self,
        metrics: list[SystemMetric],
        growth_rate_threshold: Optional[float] = None,
    ) -> list[AnomalyReport]:
        """
        Detect potential memory leaks by analyzing sustained memory growth.

        Uses linear regression on memory usage over time. Flags anomalies
        when consistent upward trends exceed the growth rate threshold.

        Args:
            metrics: Time-series of system metrics.
            growth_rate_threshold: Override minimum growth rate per interval.

        Returns:
            List of AnomalyReport objects for detected memory anomalies.
        """
        growth_rate_threshold = growth_rate_threshold or self.memory_leak_growth_rate
        if len(metrics) < 5:
            return []

        reports: list[AnomalyReport] = []
        mem_values = np.array([m.memory_percent for m in metrics], dtype=np.float64)

        # Check absolute threshold
        for metric in metrics:
            if metric.memory_percent >= 95.0:
                reports.append(AnomalyReport(
                    timestamp=metric.timestamp,
                    anomaly_type="memory_critical",
                    severity=Severity.CRITICAL,
                    metric_name="memory_percent",
                    expected_value=80.0,
                    observed_value=metric.memory_percent,
                    description=f"Critical memory usage on {metric.hostname}: {metric.memory_percent:.1f}%",
                ))

        # Linear regression for growth trend
        x = np.arange(len(mem_values), dtype=np.float64)
        if len(x) >= 2:
            slope = float(np.polyfit(x, mem_values, 1)[0])

            if slope > growth_rate_threshold:
                # Check for sustained growth (at least 3 consecutive increases in window)
                consecutive_increases = 0
                max_consecutive = 0
                for i in range(1, len(mem_values)):
                    if mem_values[i] > mem_values[i - 1]:
                        consecutive_increases += 1
                        max_consecutive = max(max_consecutive, consecutive_increases)
                    else:
                        consecutive_increases = 0

                if max_consecutive >= 3:
                    reports.append(AnomalyReport(
                        timestamp=metrics[-1].timestamp,
                        anomaly_type="memory_leak",
                        severity=Severity.HIGH,
                        metric_name="memory_percent",
                        expected_value=float(mem_values[0]),
                        observed_value=float(mem_values[-1]),
                        description=(
                            f"Potential memory leak on {metrics[-1].hostname}: "
                            f"memory grew from {mem_values[0]:.1f}% to {mem_values[-1]:.1f}% "
                            f"(slope: +{slope:.2f}%/interval, {max_consecutive} consecutive increases)"
                        ),
                    ))

        return reports

    def detect_network_anomalies(
        self,
        metrics: list[SystemMetric],
        spike_multiplier: Optional[float] = None,
    ) -> list[AnomalyReport]:
        """
        Detect network anomalies such as traffic spikes and unusual connection patterns.

        Args:
            metrics: Time-series of system metrics.
            spike_multiplier: Override multiplier for traffic spike detection.

        Returns:
            List of AnomalyReport objects for network anomalies.
        """
        spike_multiplier = spike_multiplier or self.network_spike_multiplier
        if len(metrics) < 3:
            return []

        reports: list[AnomalyReport] = []

        # Analyze bytes sent
        sent_values = np.array([m.network_bytes_sent for m in metrics], dtype=np.float64)
        recv_values = np.array([m.network_bytes_recv for m in metrics], dtype=np.float64)
        conn_values = np.array([m.network_connections for m in metrics], dtype=np.float64)

        # Traffic spike detection using differential analysis
        for name, values in [("network_bytes_sent", sent_values), ("network_bytes_recv", recv_values)]:
            if len(values) < 2:
                continue
            diffs = np.diff(values)
            if len(diffs) == 0:
                continue
            mean_diff = np.mean(diffs)
            std_diff = np.std(diffs)

            for i, diff in enumerate(diffs):
                if mean_diff > 0 and diff > mean_diff * spike_multiplier:
                    reports.append(AnomalyReport(
                        timestamp=metrics[i + 1].timestamp,
                        anomaly_type="network_traffic_spike",
                        severity=Severity.HIGH,
                        metric_name=name,
                        expected_value=float(mean_diff),
                        observed_value=float(diff),
                        description=(
                            f"Network traffic spike on {metrics[i + 1].hostname}: "
                            f"{name} delta = {diff:.0f} (mean: {mean_diff:.0f}, "
                            f"{diff / mean_diff:.1f}x normal)"
                        ),
                    ))

        # Connection count anomalies
        if len(conn_values) >= self.window_size:
            mean_conn = np.mean(conn_values)
            std_conn = np.std(conn_values)
            if std_conn > 0:
                for i, metric in enumerate(metrics):
                    z = (conn_values[i] - mean_conn) / std_conn
                    if abs(z) > self.zscore_threshold:
                        reports.append(AnomalyReport(
                            timestamp=metric.timestamp,
                            anomaly_type="connection_anomaly",
                            severity=Severity.MEDIUM,
                            metric_name="network_connections",
                            expected_value=float(mean_conn),
                            observed_value=float(conn_values[i]),
                            z_score=float(z),
                            description=(
                                f"Unusual connection count on {metric.hostname}: "
                                f"{conn_values[i]:.0f} connections (z-score: {z:.2f}, mean: {mean_conn:.0f})"
                            ),
                        ))

        return reports

    def detect_unusual_patterns(
        self,
        metrics: list[SystemMetric],
    ) -> list[AnomalyReport]:
        """
        Detect general unusual patterns across all metrics using
        multi-dimensional analysis.

        Checks for:
        - High load average relative to CPU
        - Unusual process count spikes
        - Disk space critical levels
        - Combined metric anomalies

        Args:
            metrics: Time-series of system metrics.

        Returns:
            List of AnomalyReport objects for detected unusual patterns.
        """
        if not metrics:
            return []

        reports: list[AnomalyReport] = []

        for metric in metrics:
            # High load average
            if metric.load_average_1m > 0 and metric.cpu_percent > 0:
                expected_load = metric.cpu_percent / 100.0 * 4.0  # Rough estimate for 4-core
                if metric.load_average_1m > expected_load * 2 and metric.load_average_1m > 4.0:
                    reports.append(AnomalyReport(
                        timestamp=metric.timestamp,
                        anomaly_type="high_load_average",
                        severity=Severity.MEDIUM,
                        metric_name="load_average_1m",
                        expected_value=expected_load,
                        observed_value=metric.load_average_1m,
                        description=(
                            f"High load average on {metric.hostname}: "
                            f"{metric.load_average_1m:.2f} (expected ~{expected_load:.2f} based on CPU)"
                        ),
                    ))

            # Disk space critical
            if metric.disk_percent >= 95.0:
                reports.append(AnomalyReport(
                    timestamp=metric.timestamp,
                    anomaly_type="disk_critical",
                    severity=Severity.CRITICAL,
                    metric_name="disk_percent",
                    expected_value=80.0,
                    observed_value=metric.disk_percent,
                    description=f"Critical disk usage on {metric.hostname}: {metric.disk_percent:.1f}%",
                ))
            elif metric.disk_percent >= 90.0:
                reports.append(AnomalyReport(
                    timestamp=metric.timestamp,
                    anomaly_type="disk_warning",
                    severity=Severity.HIGH,
                    metric_name="disk_percent",
                    expected_value=80.0,
                    observed_value=metric.disk_percent,
                    description=f"High disk usage on {metric.hostname}: {metric.disk_percent:.1f}%",
                ))

        # Process count anomalies
        if len(metrics) >= self.window_size:
            proc_values = np.array([m.process_count for m in metrics], dtype=np.float64)
            mean_proc = np.mean(proc_values)
            std_proc = np.std(proc_values)
            if std_proc > 0:
                for i, metric in enumerate(metrics):
                    z = (proc_values[i] - mean_proc) / std_proc
                    if abs(z) > self.zscore_threshold:
                        reports.append(AnomalyReport(
                            timestamp=metric.timestamp,
                            anomaly_type="process_count_anomaly",
                            severity=Severity.MEDIUM,
                            metric_name="process_count",
                            expected_value=float(mean_proc),
                            observed_value=float(proc_values[i]),
                            z_score=float(z),
                            description=(
                                f"Unusual process count on {metric.hostname}: "
                                f"{proc_values[i]:.0f} processes (z-score: {z:.2f}, mean: {mean_proc:.0f})"
                            ),
                        ))

        return reports

    def analyze_all(self, metrics: list[SystemMetric]) -> list[AnomalyReport]:
        """
        Run all anomaly detection methods and return combined results.

        Args:
            metrics: Time-series of system metrics.

        Returns:
            Combined list of all detected anomalies.
        """
        reports: list[AnomalyReport] = []
        reports.extend(self.detect_cpu_spikes(metrics))
        reports.extend(self.detect_memory_leaks(metrics))
        reports.extend(self.detect_network_anomalies(metrics))
        reports.extend(self.detect_unusual_patterns(metrics))
        return reports
