import os

WHATSAPP_PHONE = os.getenv("WHATSAPP_PHONE", "+54XXXXXXXXXX")
WHATSAPP_APIKEY = os.getenv("WHATSAPP_APIKEY", "")

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")

BACKEND_API_URL = os.getenv("BACKEND_API_URL", "http://backend:8000")

NETWORK_INTERFACE = os.getenv("NETWORK_INTERFACE", "eth0")

PORT_SCAN_THRESHOLD = int(os.getenv("PORT_SCAN_THRESHOLD", "10"))
ANOMALY_THRESHOLD = float(os.getenv("ANOMALY_THRESHOLD", "2.0"))
TIME_WINDOW = int(os.getenv("TIME_WINDOW", "10"))
BASELINE_INTERVAL = int(os.getenv("BASELINE_INTERVAL", "60"))

HONEYPOT_PORTS = [int(p) for p in os.getenv("HONEYPOT_PORTS", "23,21,3389,1433,3306").split(",")]

WHITELIST_IPS = os.getenv("WHITELIST_IPS", "127.0.0.1,192.168.1.1").split(",")

ALERT_COOLDOWN = int(os.getenv("ALERT_COOLDOWN", "60"))
ENABLE_GEOIP = os.getenv("ENABLE_GEOIP", "true").lower() == "true"
LOG_FILE = os.getenv("LOG_FILE", "threatsentinel.log")
