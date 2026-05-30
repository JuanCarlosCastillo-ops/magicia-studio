from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.security import create_access_token, get_current_user, hash_password, require_roles, verify_password
from app.schemas import AuthResponse, LoginRequest, UserCreate, UserResponse
from app.services import repository as repo
from app.services.audit import log_event

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=AuthResponse)
def login(payload: LoginRequest) -> dict:
    user = repo.get_user_by_email(str(payload.email))
    if not user or not int(user.get("is_active", 0)) or not verify_password(payload.password, user["password_hash"]):
        log_event(str(payload.email), "auth.login_failed", "user", "unknown", {"email": str(payload.email)})
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Credenciales inválidas")
    token = create_access_token(user)
    log_event(user["email"], "auth.login", "user", user["id"], {"role": user["role"]})
    return {"access_token": token, "token_type": "bearer", "user": repo.public_user(user)}


@router.get("/me", response_model=UserResponse)
def me(user: dict = Depends(get_current_user)) -> dict:
    return repo.public_user(user)


@router.post("/users", response_model=UserResponse)
def create_user(payload: UserCreate, actor: dict = Depends(require_roles("admin", "coordinator"))) -> dict:
    if repo.get_user_by_email(str(payload.email)):
        raise HTTPException(409, "Ya existe un usuario con ese correo")
    user = repo.create_user(
        email=str(payload.email),
        name=payload.name,
        role=payload.role,
        password_hash=hash_password(payload.password),
        is_active=1,
    )
    log_event(actor["email"], "user.created", "user", user["id"], {"email": user["email"], "role": user["role"]})
    return repo.public_user(user)


@router.get("/users", response_model=list[UserResponse])
def list_users(actor: dict = Depends(require_roles("admin", "coordinator"))) -> list[dict]:
    return [repo.public_user(u) for u in repo.list_users()]
