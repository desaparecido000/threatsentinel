import time
import logging
import urllib.parse
from collections import defaultdict

from engine.config import WHATSAPP_PHONE, WHATSAPP_APIKEY, TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, ALERT_COOLDOWN, ENABLE_GEOIP

logger = logging.getLogger("ThreatSentinel.Notifier")

_last_alert: dict = defaultdict(lambda: 0)

try:
    import requests
    REQUESTS_OK = True
except ImportError:
    REQUESTS_OK = False

SEVERITY_EMOJI = {"critical": "🚨", "high": "⚠️", "medium": "🔔", "low": "ℹ️"}


def _get_geoip(ip: str) -> str:
    if not REQUESTS_OK or not ENABLE_GEOIP:
        return ""
    try:
        r = requests.get(f"http://ip-api.com/json/{ip}?fields=country,city,isp", timeout=3)
        if r.status_code == 200:
            d = r.json()
            return f"{d.get('city','?')}, {d.get('country','?')} | ISP: {d.get('isp','?')}"
    except:
        pass
    return ""


def _cooldown_ok(key: str) -> bool:
    now = time.time()
    if now - _last_alert[key] > ALERT_COOLDOWN:
        _last_alert[key] = now
        return True
    return False


def send_whatsapp(message: str) -> bool:
    if not REQUESTS_OK or not WHATSAPP_APIKEY:
        return False
    try:
        encoded = urllib.parse.quote(message)
        url = f"https://api.callmebot.com/whatsapp.php?phone={WHATSAPP_PHONE}&text={encoded}&apikey={WHATSAPP_APIKEY}"
        r = requests.get(url, timeout=10)
        if r.status_code == 200:
            logger.info("WhatsApp alert sent")
            return True
    except Exception as e:
        logger.error(f"WhatsApp error: {e}")
    return False


def send_telegram(message: str) -> bool:
    if not REQUESTS_OK or not TELEGRAM_BOT_TOKEN:
        return False
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        r = requests.post(url, json={
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message,
            "parse_mode": "Markdown",
        }, timeout=10)
        if r.status_code == 200:
            logger.info("Telegram alert sent")
            return True
    except Exception as e:
        logger.error(f"Telegram error: {e}")
    return False


def dispatch_alert(alert: dict):
    key = f"{alert['type']}_{alert.get('src_ip', '')}_{alert.get('metric', '')}"
    if not _cooldown_ok(key):
        return

    geo = _get_geoip(alert.get("src_ip", ""))
    emoji = SEVERITY_EMOJI.get(alert.get("severity", "medium"), "⚠️")
    ts = time.strftime("%Y-%m-%d %H:%M:%S")

    lines = [f"{emoji} *{alert['type'].upper()}*"]
    lines.append(f"{'─'*30}")
    if alert.get("src_ip"):
        lines.append(f"🌐 Source IP : {alert['src_ip']}")
        if geo:
            lines.append(f"📍 Location  : {geo}")
    if alert.get("port"):
        lines.append(f"🔌 Port      : {alert['port']} ({alert.get('service','?')})")
    if alert.get("metric"):
        lines.append(f"📈 Metric    : {alert['metric']}")
        lines.append(f"📊 Current   : {alert['current']:.1f}")
        lines.append(f"📉 Baseline  : {alert['baseline']:.1f}")
        lines.append(f"🔺 Ratio     : {alert.get('ratio',0):.1f}x")
    if alert.get("count"):
        lines.append(f"📊 Total     : {alert['count']} ports")
    if alert.get("detail"):
        lines.append(f"📝 Detail    : {alert['detail']}")
    if alert.get("technique"):
        lines.append(f"🎯 MITRE     : {alert['technique']}")
    lines.append(f"⏰ Time      : {ts}")
    lines.append(f"🔴 Severity  : {alert.get('severity','unknown').upper()}")

    msg = "\n".join(lines)
    logger.warning(msg)
    send_whatsapp(msg)
    send_telegram(msg)
