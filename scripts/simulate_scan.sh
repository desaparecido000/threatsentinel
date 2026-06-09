#!/bin/bash
# Simulates a port scan using nmap against localhost
# Usage: ./simulate_scan.sh [target_ip]

TARGET="${1:-127.0.0.1}"
echo "[*] Simulating port scan against $TARGET..."
nmap -sS -p 1-1000 --min-rate 500 "$TARGET"
echo "[✓] Scan complete. Check ThreatSentinel dashboard for alerts."
