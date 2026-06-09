import time
import logging
import sys
import signal
import requests
import threading

from engine.config import NETWORK_INTERFACE, PORT_SCAN_THRESHOLD, TIME_WINDOW, ANOMALY_THRESHOLD, HONEYPOT_PORTS, LOG_FILE, BACKEND_API_URL
from engine.notifier import dispatch_alert
from engine.modules.scan_detector import PortScanDetector
from engine.modules.anomaly_detector import AnomalyDetector
from engine.modules.honeypot_listener import HoneypotListener

try:
    from scapy.all import sniff, IP, TCP, UDP
except ImportError:
    print("scapy not installed — pip install scapy")
    sys.exit(1)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)-8s] %(name)s — %(message)s",
    handlers=[logging.FileHandler(LOG_FILE), logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("ThreatSentinel")

C = type("C", (), {
    "R": "\033[91m", "G": "\033[92m", "Y": "\033[93m",
    "B": "\033[94m", "C": "\033[96m", "BOLD": "\033[1m", "X": "\033[0m"
})()


def forward_to_backend(alert: dict):
    try:
        requests.post(f"{BACKEND_API_URL}/api/alerts", json=alert, timeout=2)
    except:
        pass


class ThreatSentinel:
    def __init__(self):
        self.scan_detector = PortScanDetector(on_alert=self._on_alert)
        self.anomaly_engine = AnomalyDetector(on_alert=self._on_alert)
        self.honeypot = HoneypotListener(HONEYPOT_PORTS, on_alert=self._on_alert)
        self.running = False
        self._stats = {"packets_total": 0, "alerts_total": 0, "start_time": None}

    def _on_alert(self, alert: dict):
        self._stats["alerts_total"] += 1
        dispatch_alert(alert)
        forward_to_backend(alert)

    def _process_packet(self, pkt):
        if not pkt.haslayer(IP):
            return
        src_ip = pkt[IP].src
        pkt_len = len(pkt)
        self._stats["packets_total"] += 1
        self.anomaly_engine.record_packet(pkt_len, src_ip)
        if pkt.haslayer(TCP):
            self.scan_detector.process_packet(src_ip, pkt[TCP].dport, pkt[TCP].flags)
        elif pkt.haslayer(UDP):
            self.scan_detector.process_packet(src_ip, pkt[UDP].dport)

    def _stats_loop(self):
        last = time.time()
        while self.running:
            time.sleep(1)
            now = time.time()
            elapsed = now - last
            last = now
            pps, bps, unique = self.anomaly_engine.tick(elapsed)
            uptime = int(time.time() - self._stats["start_time"])
            hrs, rem = divmod(uptime, 3600)
            mins, secs = divmod(rem, 60)
            baseline_status = "READY" if self.anomaly_engine.baseline_ready else "LEARNING..."
            status = (
                f"\r  [{hrs:02d}:{mins:02d}:{secs:02d}] "
                f"Pkts: {self._stats['packets_total']:>8,}  "
                f"PPS: {pps:>7.1f}  "
                f"BPS: {bps/1024:>7.1f}KB/s  "
                f"IPs: {unique:>4}  "
                f"Baseline: {baseline_status}   "
            )
            sys.stdout.write(status)
            sys.stdout.flush()

    def start(self):
        self._stats["start_time"] = time.time()
        print(f"  Interface  : {NETWORK_INTERFACE}")
        print(f"  Scan thresh: {PORT_SCAN_THRESHOLD} ports / {TIME_WINDOW}s")
        print(f"  Anomaly    : {ANOMALY_THRESHOLD}x baseline")
        print(f"  Honeypots  : ports {HONEYPOT_PORTS}")
        print(f"  Backend    : {BACKEND_API_URL}")

        self.honeypot.start()
        self.running = True
        stats_thread = threading.Thread(target=self._stats_loop, daemon=True)
        stats_thread.start()

        print(f"\n  [✓] ThreatSentinel is ACTIVE — Ctrl+C to stop\n")

        try:
            sniff(iface=NETWORK_INTERFACE, prn=self._process_packet, store=False, stop_filter=lambda _: not self.running)
        except PermissionError:
            print(f"\n\n  [ERROR] Packet capture requires root. Run: sudo python -m engine.main")
            sys.exit(1)

    def stop(self):
        print(f"\n\n  [*] Shutting down...")
        self.running = False
        self.honeypot.stop()
        uptime = int(time.time() - self._stats["start_time"])
        print(f"  [✓] Session: {self._stats['packets_total']:,} packets in {uptime}s")


def main():
    sentinel = ThreatSentinel()
    def handle_exit(sig, frame):
        sentinel.stop()
        sys.exit(0)
    signal.signal(signal.SIGINT, handle_exit)
    signal.signal(signal.SIGTERM, handle_exit)
    sentinel.start()

if __name__ == "__main__":
    main()
