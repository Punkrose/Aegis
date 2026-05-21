"""
Aegis Utilities Package
=======================

Utility functions for the Aegis SOC platform, including mock data
generation for demo and development use.
"""

from aegis.utils.mock_data import (
    generate_mock_alerts,
    generate_mock_incidents,
    generate_mock_metrics,
    generate_mock_threats,
)

__all__ = [
    "generate_mock_alerts",
    "generate_mock_incidents",
    "generate_mock_metrics",
    "generate_mock_threats",
]
