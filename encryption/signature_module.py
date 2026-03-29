from .rsa_module import RSACipher

class SignatureModule:
    def __init__(self):
        self.rsa = RSACipher()

    def generate_keys(self):
        return self.rsa.generate_keys()

    def sign_message(self, message, private_key_pem):
        # Load private key first
        # In a real app we'd manage keys better, here we reinstantiate or just use the helper 
        # But RSACipher stores state. We need to load the key into it or use a fresh instance.
        # Let's use a fresh instance and load_keys method if available or just use the private key directly if the module supports it.
        # rsa_module 'sign' uses self.private_key. 
        # We need to load it.
        
        # Helper to load key into instance
        # We can just expose a helper in RSACipher or do it here.
        # rsa_module.py has load_keys_from_pem but needs both.
        # Let's just instantiate RSACipher, load the private key (we need to add a method to load just private key or pass it to sign).
        # Actually, rsa_module.py 'sign' uses self.private_key.
        # Let's add a method to load private key to RSACipher or just modify RSACipher to accept key in sign.
        # Modification is better but I already wrote it.
        # I will load the key into the instance.
        
        # We need to import serialization to load it.
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.backends import default_backend

        private_key = serialization.load_pem_private_key(
            private_key_pem.encode('utf-8'),
            password=None,
            backend=default_backend()
        )
        self.rsa.private_key = private_key
        return self.rsa.sign(message)

    def verify_signature(self, message, signature, public_key_pem):
        return self.rsa.verify(public_key_pem, message, signature)
