from cryptography.fernet import Fernet
from app.config import settings
import base64
import os

# Generate encryption key from secret key
def get_encryption_key():
    """Generate encryption key from secret key"""
    key = base64.urlsafe_b64encode(settings.secret_key.encode()[:32].ljust(32, b'0'))
    return key

# Initialize Fernet cipher
cipher = Fernet(get_encryption_key())

def encrypt_data(data: str) -> str:
    """Encrypt sensitive data"""
    if not data:
        return ""
    encrypted_data = cipher.encrypt(data.encode())
    return base64.urlsafe_b64encode(encrypted_data).decode()

def decrypt_data(encrypted_data: str) -> str:
    """Decrypt sensitive data"""
    if not encrypted_data:
        return ""
    try:
        encrypted_bytes = base64.urlsafe_b64decode(encrypted_data.encode())
        decrypted_data = cipher.decrypt(encrypted_bytes)
        return decrypted_data.decode()
    except Exception:
        return "" 