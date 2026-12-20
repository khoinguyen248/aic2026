"""Password hashing and signed session tokens."""
from __future__ import annotations

import datetime as dt

import bcrypt
import jwt

ALGORITHM = "HS256"


def hash_password(plain: str) -> str:
    if not plain or len(plain) < 8:
        raise ValueError("password must contain at least 8 characters")
    return bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt(rounds=12)).decode("ascii")


def verify_password(plain: str, password_hash: str | None) -> bool:
    if not plain or not password_hash:
        return False
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), password_hash.encode("ascii"))
    except ValueError:
        return False


def create_token(username: str, role: str, secret: str, expires_hours: float) -> tuple[str, dt.datetime]:
    if not secret:
        raise RuntimeError("JWT_SECRET is not configured")
    now = dt.datetime.now(dt.timezone.utc)
    expires_at = now + dt.timedelta(hours=expires_hours)
    payload = {"sub": username, "role": role, "iat": now, "exp": expires_at}
    return jwt.encode(payload, secret, algorithm=ALGORITHM), expires_at


def decode_token(token: str, secret: str) -> dict:
    """Return the token claims; raises ``jwt.InvalidTokenError`` when invalid or expired."""
    return jwt.decode(token, secret, algorithms=[ALGORITHM], options={"require": ["sub", "exp"]})
