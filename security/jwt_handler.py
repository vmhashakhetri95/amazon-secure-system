import os
import jwt
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

load_dotenv()
SECRET_KEY= os.getenv("JWT_SECRET_KEY")

if not SECRET_KEY:
    raise RuntimeError("JWT_SECRET_KEY IS MISSING")

ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=30

ISSUER="amazon_secure_system"
AUDIENCE="amazon_secure+api"

def create_access_token(user_id:str, role:str):
    now = datetime.now(timezone.utc)

    expire =now+timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)

    payload={
        "sub":user_id,
        "role":role,
        "iat":now,
        "exp":expire,
        "iss":ISSUER,
        "aud":AUDIENCE
    }
    token=jwt.encode(payload,
                     SECRET_KEY,
                     algorithm=ALGORITHM)
    return token

def verify_access_token(token:str):
    payload=jwt.decode(
        token,
        SECRET_KEY,
        algorithms=[ALGORITHM],
        issuer=ISSUER,
        audience=AUDIENCE,
        options={
            "require": ["sub","exp","iat","iss","aud"]
        }
    )
    return payload