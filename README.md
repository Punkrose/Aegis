# Aegis

> AI Security Operations Center for real-time threat monitoring, anomaly detection, and incident response.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue)
![FastAPI](https://img.shields.io/badge/API-FastAPI-009688)
![React](https://img.shields.io/badge/UI-React%20%2B%20Vite-61dafb)
![License](https://img.shields.io/badge/License-MIT-green)

Aegis turns raw logs, infrastructure metrics, and security events into an operator-ready SOC dashboard. It combines deterministic detection rules, statistical anomaly detection, and LLM-assisted triage into one clean workflow: detect, prioritize, investigate, and respond.

## Why Aegis

Security teams drown in noisy alerts. Aegis focuses on the workflow that matters:

- **AI-assisted threat analysis** — enrich raw log lines with severity, confidence, and incident context.
- **Real-time SOC dashboard** — monitor threats, alerts, incidents, and telemetry from one cinematic war-room UI.
- **Anomaly detection** — z-score and moving-average analysis for CPU, memory, network, and behavior spikes.
- **Incident lifecycle** — detection, containment, eradication, recovery, and closure timelines.
- **Alert management** — active, acknowledged, and resolved alert states with severity-aware triage.
- **Demo-first design** — rich mock data fallback makes the dashboard usable even without a backend.

## Architecture

```text
+---------------------------+       +-----------------------------+
| React SOC Dashboard       |       | FastAPI Backend             |
| - Threat map              | HTTP  | - REST API                  |
| - Live metrics            +------>+ - Alert lifecycle           |
| - Incident timelines      |       | - Mock/demo data            |
+-------------+-------------+       +-------------+---------------+
              |                                   |
              |                                   v
              |                    +--------------+----------------+
              |                    | Detection Engine             |
              |                    | - ThreatDetector             |
              |                    | - AnomalyDetector            |
              |                    | - LogParser                  |
              |                    | - LLM-assisted classification|
              |                    +-------------------------------+
```

## Project Structure

```text
aegis/
  api/server.py              FastAPI REST server
  engine/threat_detector.py  Rule + LLM threat analysis
  engine/anomaly_detector.py Statistical metric anomaly detection
  engine/log_parser.py       Apache/Nginx/syslog/JSON log normalization
  engine/alert_manager.py    Alert lifecycle management
  models/threat.py           Pydantic models and enums
  utils/mock_data.py         Rich demo data generators
web/
  src/pages/                 SOC dashboard pages
  src/components/            Threat cards, charts, timeline, badges
  src/lib/api.ts             API client with mock fallback
```

## Quick Start

### Backend

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
aegis
```

Backend runs at `http://localhost:8090`.

### Frontend

```bash
cd web
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`.

## API Reference

- `GET /api/health` — service health and uptime
- `GET /api/dashboard` — aggregate SOC overview
- `GET /api/threats` — list threats with filters
- `POST /api/threats/analyze` — parse and analyze raw logs
- `GET /api/alerts` — list active/acknowledged/resolved alerts
- `POST /api/alerts/{id}/acknowledge` — acknowledge alert
- `POST /api/alerts/{id}/resolve` — resolve alert
- `GET /api/metrics` — system metrics stream
- `GET /api/incidents` — incident list
- `POST /api/incidents` — create incident

## Example: Analyze Logs

```python
from aegis.engine.threat_detector import ThreatDetector
from aegis.models.threat import LogEntry

entries = [
    LogEntry(
        source="nginx",
        ip="203.0.113.10",
        method="GET",
        path="/login?user=admin' OR '1'='1",
        status=403,
        message="blocked login attempt",
    )
]

threats = ThreatDetector().analyze_logs(entries)
for threat in threats:
    print(threat.severity, threat.threat_type, threat.confidence)
```

## UI Highlights

- Neon cyberpunk SOC aesthetic
- Animated live threat feed
- Recharts-powered metric visualizations
- Global threat map visualization
- Incident response timelines
- Severity-aware glowing cards and badges
- Mock data fallback for instant demos

## License

MIT
