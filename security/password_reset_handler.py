import secrets
import hashlib

def generate_reset_token():
    return secrets.token_urlsafe(48)

def hash_reset_token(token: str):
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()