from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import padding
from cryptography.hazmat.backends import default_backend
import os
import base64

class AESCipher:
    def __init__(self):
        self.backend = default_backend()
        self.block_size = 128

    def encrypt(self, plain_text, key):
        # Generate a random 16-byte IV
        iv = os.urandom(16)
        
        # Determine algorithm based on key size (16 bytes = AES-128, 32 bytes = AES-256)
        cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=self.backend)
        encryptor = cipher.encryptor()

        # Pad the data
        padder = padding.PKCS7(self.block_size).padder()
        padded_data = padder.update(plain_text.encode('utf-8')) + padder.finalize()

        # Encrypt
        cipher_text = encryptor.update(padded_data) + encryptor.finalize()

        # Return IV + Ciphertext encoded in base64 for transport
        return base64.b64encode(iv + cipher_text).decode('utf-8')

    def decrypt(self, encrypted_text_b64, key):
        try:
            # Decode from base64
            encrypted_data = base64.b64decode(encrypted_text_b64)
            
            # Extract IV (first 16 bytes) and ciphertext
            iv = encrypted_data[:16]
            cipher_text = encrypted_data[16:]

            # Setup cipher
            cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=self.backend)
            decryptor = cipher.decryptor()

            # Decrypt
            padded_plain_text = decryptor.update(cipher_text) + decryptor.finalize()

            # Unpad
            unpadder = padding.PKCS7(self.block_size).unpadder()
            plain_text = unpadder.update(padded_plain_text) + unpadder.finalize()

            return plain_text.decode('utf-8')
        except Exception as e:
            return f"Decryption Failed: {str(e)}"
