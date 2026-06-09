import socket
import threading
import time
import logging

logger = logging.getLogger("ThreatSentinel.Honeypot")

SERVICE_MAP = {21: "FTP", 23: "Telnet", 3389: "RDP", 1433: "MSSQL", 3306: "MySQL"}


class HoneypotListener:
    def __init__(self, ports: list, on_alert=None):
        self.ports = ports
        self.on_alert = on_alert
        self.sockets = []
        self.running = False
        self.threads = []

    def _listen_port(self, port: int):
        try:
            srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            srv.bind(("0.0.0.0", port))
            srv.listen(5)
            srv.settimeout(1.0)
            self.sockets.append(srv)

            svc = SERVICE_MAP.get(port, "Unknown")
            logger.info(f"Honeypot listening on port {port} ({svc})")

            while self.running:
                try:
                    conn, addr = srv.accept()
                    src_ip = addr[0]
                    logger.critical(f"HONEYPOT port {port} ({svc}) hit from {src_ip}")
                    conn.close()
                    if self.on_alert:
                        self.on_alert({
                            "type": "honeypot",
                            "src_ip": src_ip,
                            "port": port,
                            "service": svc,
                            "severity": "critical",
                            "timestamp": time.time(),
                            "technique": "T1046",
                        })
                except socket.timeout:
                    continue
                except:
                    break
        except PermissionError:
            logger.error(f"Cannot bind port {port} — run as root/admin")
        except OSError as e:
            logger.error(f"Port {port} already in use: {e}")

    def start(self):
        self.running = True
        for port in self.ports:
            t = threading.Thread(target=self._listen_port, args=(port,), daemon=True)
            t.start()
            self.threads.append(t)

    def stop(self):
        self.running = False
        for s in self.sockets:
            try:
                s.close()
            except:
                pass
