class SpoofDetector:
    def __init__(self):
        self.known_ips = {} # Simulating known trusted IPs

    def register_user(self, user_name, ip_address):
        self.known_ips[user_name] = ip_address

    def check_packet(self, sender_name, source_ip):
        if sender_name in self.known_ips:
            if self.known_ips[sender_name] != source_ip:
                return True, f"Possible IP Spoofing Detected! Expected {self.known_ips[sender_name]}, got {source_ip}"
            return False, "Source IP Verified"
        return False, "Unknown User (New)"

    def simulate_spoof(self, user_name, fake_ip):
        return self.check_packet(user_name, fake_ip)
