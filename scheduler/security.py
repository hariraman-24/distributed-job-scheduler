from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
from datetime import datetime, timedelta
from typing import Any

from .errors import AuthError, ValidationError
from .timeutils import parse_iso, to_iso, utcnow

PBKDF2_ITERATIONS = 260_000


def hash_password(password: str) -> str:
    if len(password) < 8:
        raise ValidationError("Password must contain at least 8 characters")
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, PBKDF2_ITERATIONS)
    return f"pbkdf2_sha256${PBKDF2_ITERATIONS}${_b64(salt)}${_b64(digest)}"


def verify_password(password: str, password_hash: str) -> bool:
    try:
        scheme, iterations_text, salt_text, digest_text = password_hash.split("$", 3)
        if scheme != "pbkdf2_sha256":
            return False
        iterations = int(iterations_text)
        salt = _unb64(salt_text)
        expected = _unb64(digest_text)
    except (ValueError, TypeError):
        return False
    actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return hmac.compare_digest(actual, expected)


def make_secret() -> str:
    return secrets.token_urlsafe(32)


def create_token(user: dict[str, Any], secret: str, ttl_hours: int = 12) -> str:
    header = {"alg": "HS256", "typ": "JWT-lite"}
    payload = {
        "sub": str(user["id"]),
        "email": user["email"],
        "role": user.get("role", "member"),
        "exp": to_iso(utcnow() + timedelta(hours=ttl_hours)),
    }
    signing_input = f"{_json_b64(header)}.{_json_b64(payload)}"
    signature = hmac.new(secret.encode("utf-8"), signing_input.encode("utf-8"), hashlib.sha256).digest()
    return f"{signing_input}.{_b64(signature)}"


def verify_token(token: str, secret: str) -> dict[str, Any]:
    try:
        header_text, payload_text, signature_text = token.split(".", 2)
        signing_input = f"{header_text}.{payload_text}"
        expected = hmac.new(secret.encode("utf-8"), signing_input.encode("utf-8"), hashlib.sha256).digest()
        if not hmac.compare_digest(_unb64(signature_text), expected):
            raise AuthError("Invalid token signature")
        payload = json.loads(_unb64(payload_text))
        expires_at = parse_iso(payload.get("exp"))
    except AuthError:
        raise
    except Exception as exc:
        raise AuthError("Invalid bearer token") from exc
    if expires_at is None or expires_at <= utcnow():
        raise AuthError("Bearer token has expired")
    return payload


def _json_b64(value: dict[str, Any]) -> str:
    return _b64(json.dumps(value, separators=(",", ":"), sort_keys=True).encode("utf-8"))


def _b64(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")


def _unb64(value: str) -> bytes:
    padding = "=" * (-len(value) % 4)
    return base64.urlsafe_b64decode(value + padding)
