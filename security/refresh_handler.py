import secrets
import hashlib

def create_refresh_token():
    return secrets.token_urlsafe(48)

def hash_refresh_token(token:str):
    return hashlib.sha256(
        token.encode("utf-8")
    ).hexdigest()
