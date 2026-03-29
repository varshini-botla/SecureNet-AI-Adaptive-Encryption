from flask import Flask, render_template, request, jsonify
import os
import secrets
import time
import threading

# Import our modules
from encryption.aes_module import AESCipher
from encryption.rsa_module import RSACipher
from encryption.dh_module import DHCipher
from encryption.hashing_module import HashingModule
from encryption.signature_module import SignatureModule
from attack_simulator.dos_simulation import DoSDetector
from attack_simulator.spoof_detection import SpoofDetector
from attack_simulator.replay_detection import ReplayDetector
from database.db_manager import init_db, log_event, get_logs
from certificate.generate_cert import generate_certificate

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# Global State
SYSTEM_STATE = {
    "encryption_level": 1,
    "threat_detected": False,
    "active_attacks": [],
    "message_count": 0
}

# User Simulation (Keys)
USERS = {
    "UserA": {},
    "UserB": {}
}

# Crypto Instances
aes_cipher = AESCipher()
rsa_cipher = RSACipher()
dh_cipher = DHCipher()
signature_module = SignatureModule()
dos_detector = DoSDetector()
spoof_detector = SpoofDetector()
replay_detector = ReplayDetector()

# Initialize System
def initialize_system():
    print("Initializing System...")
    init_db()
    # Generate Certs
    generate_certificate()
    
    # Generate RSA Keys for Users
    print("Generating RSA Keys...")
    USERS["UserA"]["private"], USERS["UserA"]["public"] = rsa_cipher.generate_keys()
    USERS["UserB"]["private"], USERS["UserB"]["public"] = rsa_cipher.generate_keys()
    
    # Generate DH Parameters and Keys
    print("Generating DH Parameters...")
    dh_cipher.generate_parameters()
    USERS["UserA"]["dh_private"] = dh_cipher.generate_private_key() # Returns public PEM, stores private in instance? 
    # Wait, DHCipher instance is stateful for ONE key pair. We need separate instances or management.
    # For this academic demo, let's just stick to RSA for key exchange/hybrid or assume DH key shared.
    # Actually, let's use AES keys derived from a "session" for simplicity or show the logic.
    # We will use pre-shared AES keys for Level 1/2 and generate new ones for Level 3 via RSA.
    
    USERS["UserA"]["aes_key"] = os.urandom(16) # 128 bit
    USERS["UserB"]["aes_key"] = USERS["UserA"]["aes_key"] # Shared secret
    
    USERS["UserA"]["aes_key_256"] = os.urandom(32) # 256 bit
    USERS["UserB"]["aes_key_256"] = USERS["UserA"]["aes_key_256"]

    # Register IP for spoof detection
    spoof_detector.register_user("UserA", "192.168.1.10")
    spoof_detector.register_user("UserB", "192.168.1.20")

initialize_system()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/status')
def get_status():
    logs = get_logs(10)
    return jsonify({
        "state": SYSTEM_STATE,
        "logs": logs
    })

@app.route('/api/reset', methods=['POST'])
def reset_system():
    SYSTEM_STATE["encryption_level"] = 1
    SYSTEM_STATE["threat_detected"] = False
    SYSTEM_STATE["active_attacks"] = []
    log_event("SYSTEM", "System Reset", "Level 1", "State cleared")
    return jsonify({"status": "reset"})

@app.route('/api/simulate_attack', methods=['POST'])
def simulate_attack():
    attack_type = request.json.get('type')
    
    if attack_type == 'dos':
        dos_detector.simulate_attack()
        is_attack, msg = dos_detector.is_under_attack()
        if is_attack:
            SYSTEM_STATE["threat_detected"] = True
            SYSTEM_STATE["active_attacks"].append("DoS")
            SYSTEM_STATE["encryption_level"] = 3 # Upgrade immediately
            log_event("ALERT", msg, "Level 3", "DoS Traffic Simulated")
            
    elif attack_type == 'spoof':
        # Simulate a spoofed packet
        is_spoof, msg = spoof_detector.simulate_spoof("UserA", "10.0.0.666") # Fake IP
        if is_spoof:
            SYSTEM_STATE["threat_detected"] = True
            SYSTEM_STATE["active_attacks"].append("Spoofing")
            SYSTEM_STATE["encryption_level"] = 3
            log_event("ALERT", msg, "Level 3", "Spoofed IP Detected")

    elif attack_type == 'replay':
        # Simulate replay
        is_replay, msg = replay_detector.check_packet("msg_123", time.time() - 100) # Old packet
        if is_replay:
            SYSTEM_STATE["threat_detected"] = True
            SYSTEM_STATE["active_attacks"].append("Replay")
            SYSTEM_STATE["encryption_level"] = 3
            log_event("ALERT", msg, "Level 3", "Replay Simulation")

    return jsonify({"status": "attack_simulated", "msg": msg})

@app.route('/api/send_message', methods=['POST'])
def send_message():
    data = request.json
    message = data.get('message', '')
    sender = data.get('sender', 'UserA')
    receiver = data.get('receiver', 'UserB')
    sensitivity = data.get('sensitivity', 'low')

    # Security Logic: Dynamic Switching
    keywords = ["confidential", "secret", "password", "key", "bank"]
    has_keywords = any(k in message.lower() for k in keywords)
    
    current_level = SYSTEM_STATE["encryption_level"]
    
    # Logic to upgrade
    target_level = 1
    if sensitivity == 'high' or has_keywords or SYSTEM_STATE["threat_detected"]:
        target_level = 3
    elif sensitivity == 'medium':
        target_level = max(2, current_level)
    
    # Stay at high if threat detected
    if SYSTEM_STATE["threat_detected"]:
        target_level = 3
        
    SYSTEM_STATE["encryption_level"] = target_level
    
    # Perform Encryption
    response_data = {}
    
    start_time = time.time()
    
    if target_level == 1:
        # Level 1: AES-128 + SHA-256
        key = USERS[sender]["aes_key"]
        encrypted_msg = aes_cipher.encrypt(message, key)
        msg_hash = HashingModule.generate_hash(message, 'sha256')
        
        response_data = {
            "cipher_text": encrypted_msg,
            "hash": msg_hash,
            "method": "AES-128 (CBC) + SHA-256",
            "keys_used": "Static AES-128 Key"
        }
        
    elif target_level == 2:
        # Level 2: AES-256 + HMAC-SHA256 + RSA Signature
        key = USERS[sender]["aes_key_256"]
        encrypted_msg = aes_cipher.encrypt(message, key)
        msg_hmac = HashingModule.generate_hmac(key, message, 'sha256')
        
        # Sign with Sender's Private Key
        signature = signature_module.sign_message(message, USERS[sender]["private"])
        
        response_data = {
            "cipher_text": encrypted_msg,
            "hash": msg_hmac, # HMAC is hash
            "signature": signature,
            "method": "AES-256 + HMAC + RSA Signature",
            "keys_used": "Static AES-256 Key"
        }
    
    elif target_level == 3:
        # Level 3: Hybrid (RSA encrypts AES Key) + AES-256 + SHA-512 + HMAC + Sig
        # Logic: Generate ephemeral AES key, Encrypt it with Receiver's Public Key
        
        ephemeral_key = os.urandom(32)
        
        # Encrypt Message with ephemeral key
        encrypted_msg = aes_cipher.encrypt(message, ephemeral_key)
        
        # Encrypt Ephemeral Key with Receiver's Public Key
        encrypted_key_b64 = rsa_cipher.encrypt(USERS[receiver]["public"], ephemeral_key.decode('latin-1')) # Need bytes
        # Wait, aes_cipher encrypt takes bytes or string? It takes string and encodes.
        # rsa encrypt takes string encoded msg.
        # Ephemeral key is bytes. Decode for transport simulation?
        # Actually aes_cipher defines AES(key). Key must be bytes.
        # Let's fix ephemeral key handling.
        
        # Correct approach for demo:
        # 1. AES Encrypt message
        enc_msg = aes_cipher.encrypt(message, ephemeral_key)
        
        # 2. RSA Encrypt AES Key
        # ephemeral_key is bytes. 
        # rsa.encrypt expects string in my module? "message.encode('utf-8')".
        # I should probably update rsa_module to handle bytes or just decode latin-1.
        enc_key = rsa_cipher.encrypt(USERS[receiver]["public"], ephemeral_key.decode('latin-1'))
        
        msg_hash = HashingModule.generate_hash(message, 'sha512')
        msg_hmac = HashingModule.generate_hmac(ephemeral_key, message, 'sha512')
        signature = signature_module.sign_message(message, USERS[sender]["private"])
        
        response_data = {
            "cipher_text": enc_msg,
            "encrypted_key": enc_key,
            "hash": msg_hash,
            "signature": signature,
            "method": "Hybrid (RSA+AES-256) + SHA-512 + HMAC + Sig",
            "keys_used": "Ephemeral AES Key (RSA Protected)"
        }

    processing_time = round((time.time() - start_time) * 1000, 2)
    response_data["processing_time"] = f"{processing_time} ms"
    response_data["level"] = target_level
    
    # Log
    log_event("MESSAGE", f"Message from {sender} to {receiver}", f"Level {target_level}", f"Method: {response_data['method']}")
    
    return jsonify(response_data)


if __name__ == "__main__":
    app.run(debug=True, port=5000)
