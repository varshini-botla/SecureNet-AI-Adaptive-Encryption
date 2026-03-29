import time
import random

class DoSDetector:
    def __init__(self, threshold=10, time_window=5):
        self.packet_log = []
        self.threshold = threshold
        self.time_window = time_window

    def log_packet(self, source_ip):
        current_time = time.time()
        self.packet_log.append({'ip': source_ip, 'time': current_time})
        self.cleanup_logs(current_time)

    def cleanup_logs(self, current_time):
        self.packet_log = [p for p in self.packet_log if current_time - p['time'] <= self.time_window]

    def is_under_attack(self):
        # Count packets per IP or total
        # Simple total count check
        if len(self.packet_log) > self.threshold:
            return True, "High Traffic Volume Detected (DoS Simulation)"
        return False, "Normal Traffic"

    def simulate_attack(self):
        # Generate fake packets
        for _ in range(self.threshold + 5):
            self.log_packet(f"192.168.1.{random.randint(1,255)}")
        return True
