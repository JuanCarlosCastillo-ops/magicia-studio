from __future__ import annotations

from typing import Any

from app.core.database import db, dumps, loads, new_id, utcnow


def log_event(actor: str, action: str, entity_type: str, entity_id: str, details: dict[str, Any]) -> None:
    with db() as conn:
        conn.execute(
            """
            INSERT INTO audit_events (id, actor, action, entity_type, entity_id, details, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (new_id("aud"), actor, action, entity_type, entity_id, dumps(details), utcnow()),
        )


def list_events(limit: int = 100) -> list[dict[str, Any]]:
    with db() as conn:
        rows = conn.execute("SELECT * FROM audit_events ORDER BY created_at DESC LIMIT ?", (limit,))
        events = []
        for row in rows:
            item = dict(row)
            item["details"] = loads(item["details"], {})
            events.append(item)
        return events
