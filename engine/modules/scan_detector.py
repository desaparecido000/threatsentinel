import time
import threading
from collections import defaultdict, deque

from engine.config import PORT_SCAN_THRESHOLD, TIME_WINDOW, WHITELIST_IPS


class PortScanDetector:
    def __init__(self, on_alert=None):
        self._activity: dict = defaultdict(deque)
        self._alerted: set = set()
        self.lock = threading.Lock()
        self.on_alert = on_alert

    def process_packet(self, src_ip: str, dst_port: int, flags=None):
        if src_ip in WHITELIST_IPS:
            return

        now = time.time()
        with self.lock:
            dq = self._activity[src_ip]
            dq.append((now, dst_port))
            while dq and now - dq[0][0] > TIME_WINDOW:
                dq.popleft()

            unique_ports = {p for _, p in dq}
            count = len(unique_ports)

            if count >= PORT_SCAN_THRESHOLD and src_ip not in self._alerted:
                self._alerted.add(src_ip)
                severity = (
                    "critical" if count > PORT_SCAN_THRESHOLD * 3 else
                    "high" if count > PORT_SCAN_THRESHOLD * 1.5 else "medium"
                )
                if self.on_alert:
                    self.on_alert({
                        "type": "port_scan",
                        "src_ip": src_ip,
                        "ports": list(unique_ports),
                        "count": count,
                        "severity": severity,
                        "timestamp": now,
                        "technique": "T1046",
                    })
            elif count < PORT_SCAN_THRESHOLD // 2 and src_ip in self._alerted:
                self._alerted.discard(src_ip)

    def stats(self) -> dict:
        with self.lock:
            return {ip: len({p for _, p in dq}) for ip, dq in self._activity.items() if dq}
