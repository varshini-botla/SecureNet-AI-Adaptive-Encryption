from cryptography.hazmat.primitives.asymmetric import dh
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend

class DHCipher:
    def __init__(self):
        self.parameters = None
        self.private_key = None
        self.public_key = None
        self.shared_key = None

    def generate_parameters(self):
        # Generate parameters (p and g)
        # Note: In a real scenario, use pre-generated standard parameters (RFC 3526) for performance.
        # Generating 2048-bit parameters takes time. For this academic demo, we might use smaller or pre-defined.
        # Using 512 for speed in demo, or 2048 if performance allows. 
        # sticking to 2048 as per best practice but might be slow on init.
        # Let's use 1024 to be faster for demo but still 'crypto'.
        self.parameters = dh.generate_parameters(generator=2, key_size=1024, backend=default_backend())

    def get_parameters_pem(self):
        return self.parameters.parameter_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.ParameterFormat.PKCS3
        ).decode('utf-8')

    def load_parameters_pem(self, pem_data):
        self.parameters = serialization.load_pem_parameters(
            pem_data.encode('utf-8'), 
            backend=default_backend()
        )

    def generate_private_key(self):
        if not self.parameters:
            raise Exception("Parameters not set")
        self.private_key = self.parameters.generate_private_key()
        self.public_key = self.private_key.public_key()
        return self.get_public_key_pem()

    def get_public_key_pem(self):
        return self.public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        ).decode('utf-8')

    def compute_shared_key(self, peer_public_key_pem):
        peer_public_key = serialization.load_pem_public_key(
            peer_public_key_pem.encode('utf-8'),
            backend=default_backend()
        )
        self.shared_key = self.private_key.exchange(peer_public_key)
        return self.shared_key
