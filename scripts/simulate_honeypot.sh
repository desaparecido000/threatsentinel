#!/bin/bash
# Simulates a honeypot connection attempt
# Usage: ./simulate_honeypot.sh [port]

PORT="${1:-23}"
echo "[*] Simulating honeypot connection to port $PORT..."
timeout 2 bash -c "echo 'test' > /dev/tcp/127.0.0.1/$PORT" 2>/dev/null
echo "[✓] Connection attempt sent. Check ThreatSentinel dashboard."
