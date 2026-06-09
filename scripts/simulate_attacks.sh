#!/bin/bash
# Simulates attack traffic: nmap + hydra brute force + curl exploit attempt
# Usage: ./simulate_attacks.sh [target_ip]

TARGET="${1:-127.0.0.1}"

echo "===== ThreatSentinel Attack Simulator ====="
echo "Target: $TARGET"
echo ""

echo "[1/3] Port scan (nmap -sS 1-500)..."
nmap -sS -p 1-500 --min-rate 300 "$TARGET" 2>/dev/null
echo ""

echo "[2/3] Service scan (nmap -sV)..."
nmap -sV -p 22,80,443,8080 "$TARGET" 2>/dev/null
echo ""

echo "[3/3] Web path discovery..."
for path in admin login wp-admin .env config.php; do
  curl -s -o /dev/null -w "%{http_code}" "http://$TARGET/$path" 2>/dev/null || true
  echo " /$path"
done

echo ""
echo "[✓] Attack simulation complete. Check ThreatSentinel dashboard."
