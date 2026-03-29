import time

class ReplayDetector:
    def __init__(self, time_window=10):
        # Store seen nonces or timestamps
        # Format: {sender: [list of packet_ids/timestamps]}
        # For simplicity, we'll use packet hash/id and time
        self.seen_packets = {}
        self.time_window = time_window

    def check_packet(self, packet_id, timestamp):
        current_time = time.time()
        
        # Check timestamp freshness
        if current_time - timestamp > self.time_window:
            return True, "Packet too old (Possible Replay)"
            
        # Check if packet ID seen before
        if packet_id in self.seen_packets:
            return True, f"Packet ID {packet_id} already processed (Replay Attack Detected)"
            
        # Register packet
        self.seen_packets[packet_id] = current_time
        self.cleanup()
        return False, "Packet Fresh"

    def cleanup(self):
        current_time = time.time()
        # Remove old packets
        to_remove = []
        for pid, ts in self.seen_packets.items():
            if current_time - ts > self.time_window:
                to_remove.append(pid)
        for pid in to_remove:
            del self.seen_packets[pid]
