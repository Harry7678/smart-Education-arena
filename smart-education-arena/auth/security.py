
import os
import secrets
from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

def hash_password(password: str) -> str:
    return password_hash.hash(password)

def verify_password(password: str, hashed: str) -> bool:
    return password_hash.verify(password, hashed)

def create_access_token(data: dict, expires_delta=None) -> str:
    secret = os.getenv("SEA_JWT_SECRET")
    if not secret:
        raise RuntimeError("SEA_JWT_SECRET is not configured")

    payload = data.copy()
    now = datetime.now(timezone.utc)
    payload["iat"] = now
    payload["exp"] = now + (
        expires_delta or timedelta(hours=8)
    )
    payload.setdefault("jti", secrets.token_urlsafe(32))

    return jwt.encode(payload, secret, algorithm="HS256")

def decode_access_token(token: str) -> dict:
    secret = os.getenv("SEA_JWT_SECRET")
    if not secret:
        raise RuntimeError("SEA_JWT_SECRET is not configured")

    return jwt.decode(token, secret, algorithms=["HS256"])
