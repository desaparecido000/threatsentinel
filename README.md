# ThreatSentinel SOC — Local Security Operations Center

Real-time network threat detection platform with web dashboard, SIEM integration, and automated response.

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                   ThreatSentinel SOC                 │
├─────────────┬──────────────┬───────────┬────────────┤
│  Engine      │  Backend     │ Dashboard │  SIEM      │
│ (Python +    │  (FastAPI)   │ (React +  │ (Loki +    │
│  Scapy)      │              │  Vite)    │  Grafana)  │
└──────┬───────┴──────┬───────┴─────┬─────┴─────┬──────┘
       │              │             │           │
       ▼              ▼             ▼           ▼
  Packet Capture   REST API       Web UI     Log Storage
  + Detection      + SSE          + Alerts   + Dashboards
```

### Components

| Component | Tech | Role |
|-----------|------|------|
| **Engine** | Python 3.13 + Scapy | Packet capture, port scan detection, traffic anomaly, honeypot listener |
| **Backend** | FastAPI | REST API, SSE streaming, alert storage |
| **Dashboard** | React + Vite + TypeScript | Real-time alert feed, stats, engine control |
| **SIEM** | Grafana + Loki | Log aggregation and visualization |
| **Notifiers** | WhatsApp + Telegram | Push alerts to your phone |

### Detection Modules

| Module | What it detects | MITRE ATT&CK |
|--------|----------------|--------------|
| Port Scan Detector | Any IP hitting N+ ports in T seconds | T1046 |
| Anomaly Engine | Traffic spikes vs rolling baseline | T1046 |
| Honeypot Listener | Connections to unused sensitive ports | T1046 |

## Quick Start

```bash
git clone https://github.com/desaparecido000/threatsentinel.git
cd threatsentinel/docker
docker compose up -d
```

Then open:
- **Dashboard:** http://localhost:3000
- **Grafana:** http://localhost:3001 (admin / threatsentinel)
- **API:** http://localhost:8000/docs

## Configuration

Set environment variables in `docker-compose.yml`:

| Variable | Default | Description |
|----------|---------|-------------|
| `NETWORK_INTERFACE` | `eth0` | Network interface to capture |
| `PORT_SCAN_THRESHOLD` | `10` | Ports in window to trigger alert |
| `TIME_WINDOW` | `10` | Scan detection window (seconds) |
| `ANOMALY_THRESHOLD` | `2.0` | Multiplier vs baseline to alert |
| `HONEYPOT_PORTS` | `23,21,3389,1433,3306` | Honeypot listener ports |
| `WHATSAPP_PHONE` | — | Phone for WhatsApp alerts |
| `WHATSAPP_APIKEY` | — | CallMeBot API key |
| `TELEGRAM_BOT_TOKEN` | — | Telegram bot token |
| `TELEGRAM_CHAT_ID` | — | Telegram chat ID |

## Attack Simulation

```bash
# Port scan
./scripts/simulate_scan.sh

# Honeypot connection
./scripts/simulate_honeypot.sh

# Full attack chain
./scripts/simulate_attacks.sh
```

## Project Structure

```
threatsentinel/
├── engine/              # Detection engine
│   ├── main.py          # Entry point
│   ├── config.py        # Configuration
│   ├── notifier.py      # WhatsApp + Telegram alerts
│   ├── modules/
│   │   ├── scan_detector.py
│   │   ├── anomaly_detector.py
│   │   └── honeypot_listener.py
│   └── Dockerfile
├── backend/             # FastAPI REST API
│   ├── main.py
│   ├── models.py
│   └── Dockerfile
├── dashboard/           # React web UI
│   ├── src/
│   │   ├── App.tsx
│   │   ├── components/
│   │   └── types.ts
│   └── Dockerfile
├── docker/              # Docker Compose + configs
│   ├── docker-compose.yml
│   └── grafana/
├── scripts/             # Attack simulation
│   ├── simulate_scan.sh
│   ├── simulate_honeypot.sh
│   └── simulate_attacks.sh
└── README.md
```

## Roadmap

- [x] Port scan detection
- [x] Traffic anomaly detection
- [x] Honeypot listener
- [x] WhatsApp + Telegram alerts
- [x] Web dashboard (React)
- [x] SIEM integration (Loki + Grafana)
- [x] Docker Compose deployment
- [x] MITRE ATT&CK mapping
- [x] Attack simulation scripts
- [ ] Automated response (firewall block)
- [ ] Threat intelligence feeds
- [ ] TheHive case management integration
- [ ] Sigma rule integration

## License

MIT
