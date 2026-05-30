from __future__ import annotations

import base64
import hashlib
import hmac
import json
import secrets
from datetime import datetime, timedelta, timezone
from typing import Callable

from fastapi import Depends, Header, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.core.config import settings
from app.services import repository as repo

bearer_scheme = HTTPBearer(auto_error=False)

ROLES = {"admin", "coordinator", "teacher", "reviewer", "viewer"}
ROLE_POWER = {
    "viewer": 1,
    "teacher": 2,
    "reviewer": 3,
    "coordinator": 4,
    "admin": 5,
}


def hash_password(password: str, *, salt: str | None = None) -> str:
    if len(password) < 8:
        raise ValueError("Password must have at least 8 characters.")
    salt = salt or secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 180_000)
    return f"pbkdf2_sha256${salt}${base64.urlsafe_b64encode(digest).decode('ascii')}"


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        algorithm, salt, digest = stored_hash.split("$", 2)
    except ValueError:
        return False
    if algorithm != "pbkdf2_sha256":
        return False
    candidate = hash_password(password, salt=salt)
    return hmac.compare_digest(candidate, stored_hash)


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")


def _unb64(data: str) -> bytes:
    padding = "=" * (-len(data) % 4)
    return base64.urlsafe_b64decode(data + padding)


def create_access_token(user: dict) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user["id"],
        "email": user["email"],
        "role": user["role"],
        "iat": int(now.timestamp()),
        "exp": int((now + timedelta(minutes=settings.access_token_expire_minutes)).timestamp()),
    }
    body = _b64(json.dumps(payload, separators=(",", ":")).encode("utf-8"))
    sig = hmac.new(settings.secret_key.encode("utf-8"), body.encode("ascii"), hashlib.sha256).digest()
    return f"{body}.{_b64(sig)}"


def decode_access_token(token: str) -> dict:
    try:
        body, sig = token.split(".", 1)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc
    expected = _b64(hmac.new(settings.secret_key.encode("utf-8"), body.encode("ascii"), hashlib.sha256).digest())
    if not hmac.compare_digest(sig, expected):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token signature")
    payload = json.loads(_unb64(body))
    if int(payload.get("exp", 0)) < int(datetime.now(timezone.utc).timestamp()):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Expired token")
    return payload


def operator_user() -> dict:
    return {
        "id": "operator",
        "email": "operator@edupilot.local",
        "name": "Operator Token",
        "role": "admin",
        "is_active": 1,
    }


def require_operator_token(x_operator_token: str | None = Header(default=None)) -> None:
    """Legacy gate kept for scripts. Prefer Bearer auth in v1.4."""
    if not settings.operator_token:
        return
    if x_operator_token != settings.operator_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or missing X-Operator-Token.")


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    x_operator_token: str | None = Header(default=None),
) -> dict:
    if credentials:
        payload = decode_access_token(credentials.credentials)
        user = repo.get_user_by_id(payload["sub"])
        if not user or not int(user.get("is_active", 0)):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Inactive or missing user")
        return user
    if settings.operator_token and x_operator_token == settings.operator_token:
        return operator_user()
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Login required")


def require_roles(*allowed_roles: str) -> Callable:
    def dependency(user: dict = Depends(get_current_user)) -> dict:
        if user["role"] not in allowed_roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=f"Requires role: {', '.join(allowed_roles)}")
        return user
    return dependency


def has_course_access(user: dict, course: dict | None) -> bool:
    if not course:
        return False
    if user["role"] in {"admin", "coordinator", "reviewer"}:
        return True
    if course.get("owner_user_id") == user.get("id"):
        return True
    if course.get("visibility") == "institutional" and user["role"] in {"teacher", "viewer"}:
        return True
    return False
