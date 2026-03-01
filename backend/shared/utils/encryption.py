from cryptography.fernet import Fernet
from backend.shared.config.settings import settings
import base64

def get_cipher():
    # Ensure key is 32 url-safe base64-encoded bytes
    key = settings.ENCRYPTION_KEY
    if not key:
        # Fallback for dev/test if not set, BUT this is insecure.
        # In prod, this must be set.
        key = Fernet.generate_key().decode()
    return Fernet(key.encode() if isinstance(key, str) else key)

def encrypt_data(data: str) -> str:
    cipher = get_cipher()
    return cipher.encrypt(data.encode()).decode()

def decrypt_data(token: str) -> str:
    cipher = get_cipher()
    return cipher.decrypt(token.encode()).decode()
