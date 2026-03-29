import hashlib
import hmac

class HashingModule:
    @staticmethod
    def generate_hash(data, algorithm='sha256'):
        if algorithm == 'sha256':
            return hashlib.sha256(data.encode('utf-8')).hexdigest()
        elif algorithm == 'sha512':
            return hashlib.sha512(data.encode('utf-8')).hexdigest()
        else:
            raise ValueError("Unsupported algorithm")

    @staticmethod
    def generate_hmac(key, data, algorithm='sha256'):
        if algorithm == 'sha256':
            digest_mod = hashlib.sha256
        elif algorithm == 'sha512':
            digest_mod = hashlib.sha512
        else:
            raise ValueError("Unsupported algorithm")
        
        # Ensure key is bytes
        if isinstance(key, str):
            key = key.encode('utf-8')
            
        return hmac.new(key, data.encode('utf-8'), digest_mod).hexdigest()

    @staticmethod
    def verify_hmac(key, data, received_hmac, algorithm='sha256'):
        calculated_hmac = HashingModule.generate_hmac(key, data, algorithm)
        return hmac.compare_digest(calculated_hmac, received_hmac)
