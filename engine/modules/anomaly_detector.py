import time
import threading
from collections import deque

from engine.config import ANOMALY_THRESHOLD


class AnomalyDetector:
    def __init__(self, on_alert=None):
        self.baseline_pps = 0.0
        self.baseline_bps = 0.0
        self.baseline_ready = False
        self._samples_pps = deque(maxlen=120)
        self._samples_bps = deque(maxlen=120)
        self._pkt_count = 0
        self._byte_count = 0
        self._unique_ips: set = set()
        self.lock = threading.Lock()
        self.on_alert = on_alert

    def record_packet(self, pkt_len: int, src_ip: str):
        with self.lock:
            self._pkt_count += 1
            self._byte_count += pkt_len
            self._unique_ips.add(src_ip)

    def _update_baseline(self, pps: float, bps: float):
        self._samples_pps.append(pps)
        self._samples_bps.append(bps)
        if len(self._samples_pps) >= 10:
            self.baseline_pps = sum(self._samples_pps) / len(self._samples_pps)
            self.baseline_bps = sum(self._samples_bps) / len(self._samples_bps)
            self.baseline_ready = True

    def tick(self, elapsed: float):
        with self.lock:
            pps = self._pkt_count / elapsed if elapsed > 0 else 0
            bps = self._byte_count / elapsed if elapsed > 0 else 0
            unique = len(self._unique_ips)
            self._pkt_count = 0
            self._byte_count = 0
            self._unique_ips = set()

        self._update_baseline(pps, bps)

        if self.baseline_ready:
            if self.baseline_pps > 0 and pps > self.baseline_pps * ANOMALY_THRESHOLD:
                if self.on_alert:
                    self.on_alert({
                        "type": "traffic_anomaly",
                        "metric": "Packets/sec",
                        "current": pps,
                        "baseline": self.baseline_pps,
                        "ratio": pps / self.baseline_pps if self.baseline_pps > 0 else 0,
                        "detail": f"{unique} unique source IPs",
                        "severity": "critical" if pps > self.baseline_pps * 5 else "high",
                        "timestamp": time.time(),
                        "technique": "T1046",
                    })

            if self.baseline_bps > 0 and bps > self.baseline_bps * ANOMALY_THRESHOLD:
                if self.on_alert:
                    self.on_alert({
                        "type": "traffic_anomaly",
                        "metric": "Bytes/sec",
                        "current": bps,
                        "baseline": self.baseline_bps,
                        "ratio": bps / self.baseline_bps if self.baseline_bps > 0 else 0,
                        "detail": f"{bps/1024:.1f} KB/s",
                        "severity": "critical" if bps > self.baseline_bps * 5 else "high",
                        "timestamp": time.time(),
                        "technique": "T1046",
                    })

        return pps, bps, unique
