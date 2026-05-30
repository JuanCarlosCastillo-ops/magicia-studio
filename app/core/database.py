from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator
from uuid import uuid4

from app.core.config import settings


def utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid4().hex[:12]}"


@contextmanager
def db() -> Iterator[sqlite3.Connection]:
    settings.ensure_storage_dir()
    conn = sqlite3.connect(settings.database_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def _columns(conn: sqlite3.Connection, table: str) -> set[str]:
    return {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}


def _add_column(conn: sqlite3.Connection, table: str, definition: str) -> None:
    name = definition.split()[0]
    if name not in _columns(conn, table):
        conn.execute(f"ALTER TABLE {table} ADD COLUMN {definition}")


def init_db() -> None:
    settings.ensure_storage_dir()
    with db() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                email TEXT NOT NULL UNIQUE,
                name TEXT NOT NULL,
                role TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS courses (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                level TEXT NOT NULL,
                teacher_name TEXT NOT NULL,
                weeks INTEGER NOT NULL,
                syllabus TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS artifacts (
                id TEXT PRIMARY KEY,
                course_id TEXT NOT NULL,
                kind TEXT NOT NULL,
                title TEXT NOT NULL,
                payload TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(course_id) REFERENCES courses(id)
            );

            CREATE TABLE IF NOT EXISTS approvals (
                id TEXT PRIMARY KEY,
                artifact_id TEXT NOT NULL,
                course_id TEXT NOT NULL,
                action TEXT NOT NULL,
                connector TEXT NOT NULL,
                status TEXT NOT NULL,
                payload TEXT NOT NULL,
                result TEXT,
                created_at TEXT NOT NULL,
                decided_at TEXT,
                decided_by TEXT,
                FOREIGN KEY(artifact_id) REFERENCES artifacts(id),
                FOREIGN KEY(course_id) REFERENCES courses(id)
            );

            CREATE TABLE IF NOT EXISTS audit_events (
                id TEXT PRIMARY KEY,
                actor TEXT NOT NULL,
                action TEXT NOT NULL,
                entity_type TEXT NOT NULL,
                entity_id TEXT NOT NULL,
                details TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS course_members (
                id TEXT PRIMARY KEY,
                course_id TEXT NOT NULL,
                user_id TEXT NOT NULL,
                member_role TEXT NOT NULL,
                created_at TEXT NOT NULL,
                UNIQUE(course_id, user_id),
                FOREIGN KEY(course_id) REFERENCES courses(id),
                FOREIGN KEY(user_id) REFERENCES users(id)
            );

            CREATE TABLE IF NOT EXISTS lms_connections (
                id TEXT PRIMARY KEY,
                owner_user_id TEXT NOT NULL,
                connector TEXT NOT NULL,
                label TEXT NOT NULL,
                base_url TEXT,
                status TEXT NOT NULL,
                secrets_present INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY(owner_user_id) REFERENCES users(id)
            );

            CREATE TABLE IF NOT EXISTS course_sources (
                id TEXT PRIMARY KEY,
                course_id TEXT NOT NULL,
                filename TEXT NOT NULL,
                content_type TEXT NOT NULL,
                extracted_text TEXT NOT NULL,
                extraction_status TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(course_id) REFERENCES courses(id)
            );
            """
        )
        # Safe lightweight migrations for older ZIP/database versions.
        _add_column(conn, "courses", "owner_user_id TEXT NOT NULL DEFAULT ''")
        _add_column(conn, "courses", "visibility TEXT NOT NULL DEFAULT 'private'")
        _add_column(conn, "courses", "institution TEXT NOT NULL DEFAULT 'Piloto MagicIA'")
        _add_column(conn, "courses", "status TEXT NOT NULL DEFAULT 'draft'")
        _add_column(conn, "approvals", "risk TEXT NOT NULL DEFAULT 'medium'")
        _add_column(conn, "approvals", "requires_second_review INTEGER NOT NULL DEFAULT 0")
        _add_column(conn, "approvals", "reviewer_note TEXT")


def row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    return dict(row) if row is not None else None


def dumps(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False, indent=None)


def loads(raw: str | None, default: Any = None) -> Any:
    if raw in (None, ""):
        return default
    return json.loads(raw)


def export_json(path: str | Path) -> None:
    payload: dict[str, list[dict[str, Any]]] = {}
    with db() as conn:
        for table in ["users", "courses", "course_members", "artifacts", "approvals", "audit_events", "lms_connections", "course_sources"]:
            payload[table] = [dict(row) for row in conn.execute(f"SELECT * FROM {table}")]
    Path(path).write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
