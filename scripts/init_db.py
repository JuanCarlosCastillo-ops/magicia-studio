from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


from app.core.config import settings
from app.core.database import init_db
from app.core.security import hash_password
from app.services import repository as repo
from app.services.audit import log_event


def ensure_initial_admin() -> None:
    existing = repo.get_user_by_email(settings.initial_admin_email)
    if existing:
        return
    user = repo.create_user(
        email=settings.initial_admin_email,
        name=settings.initial_admin_name,
        role="admin",
        password_hash=hash_password(settings.initial_admin_password),
        is_active=1,
    )
    log_event(user["email"], "system.initial_admin_created", "user", user["id"], {"role": user["role"]})


if __name__ == "__main__":
    init_db()
    ensure_initial_admin()
    print(f"Database ready at {settings.database_path}")
    print(f"Initial admin: {settings.initial_admin_email}")