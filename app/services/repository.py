from __future__ import annotations

from typing import Any

from app.core.database import db, dumps, loads, new_id, row_to_dict, utcnow


def create_user(email: str, name: str, role: str, password_hash: str, is_active: int = 1) -> dict[str, Any]:
    user_id = new_id("user")
    created_at = utcnow()
    with db() as conn:
        conn.execute(
            """
            INSERT INTO users (id, email, name, role, password_hash, is_active, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (user_id, email.lower().strip(), name.strip(), role, password_hash, is_active, created_at),
        )
    return get_user_by_id(user_id) or {}


def update_user(user_id: str, *, name: str | None = None, role: str | None = None, is_active: int | None = None) -> dict[str, Any] | None:
    existing = get_user_by_id(user_id)
    if not existing:
        return None
    with db() as conn:
        conn.execute(
            """
            UPDATE users
            SET name = COALESCE(?, name), role = COALESCE(?, role), is_active = COALESCE(?, is_active)
            WHERE id = ?
            """,
            (name, role, is_active, user_id),
        )
    return get_user_by_id(user_id)


def get_user_by_email(email: str) -> dict[str, Any] | None:
    with db() as conn:
        return row_to_dict(conn.execute("SELECT * FROM users WHERE email = ?", (email.lower().strip(),)).fetchone())


def get_user_by_id(user_id: str) -> dict[str, Any] | None:
    with db() as conn:
        return row_to_dict(conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone())


def list_users() -> list[dict[str, Any]]:
    with db() as conn:
        return [dict(row) for row in conn.execute("SELECT * FROM users ORDER BY created_at DESC")]


def public_user(user: dict[str, Any]) -> dict[str, Any]:
    return {k: user[k] for k in ["id", "email", "name", "role", "is_active", "created_at"] if k in user}


def create_course(
    title: str,
    level: str,
    teacher_name: str,
    weeks: int,
    syllabus: str,
    owner_user_id: str = "",
    institution: str = "Piloto MagicIA",
    visibility: str = "private",
    status: str = "draft",
) -> dict[str, Any]:
    course_id = new_id("course")
    created_at = utcnow()
    with db() as conn:
        conn.execute(
            """
            INSERT INTO courses (id, title, level, teacher_name, weeks, syllabus, created_at, owner_user_id, visibility, institution, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (course_id, title, level, teacher_name, weeks, syllabus, created_at, owner_user_id, visibility, institution, status),
        )
        if owner_user_id:
            conn.execute(
                """
                INSERT OR IGNORE INTO course_members (id, course_id, user_id, member_role, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (new_id("member"), course_id, owner_user_id, "owner", created_at),
            )
    return get_course(course_id) or {}


def list_courses() -> list[dict[str, Any]]:
    with db() as conn:
        return [dict(row) for row in conn.execute("SELECT * FROM courses ORDER BY created_at DESC")]


def list_courses_for_user(user: dict[str, Any]) -> list[dict[str, Any]]:
    if user["role"] in {"admin", "coordinator", "reviewer"} or user.get("id") == "operator":
        return list_courses()
    with db() as conn:
        return [
            dict(row)
            for row in conn.execute(
                """
                SELECT DISTINCT c.* FROM courses c
                LEFT JOIN course_members m ON m.course_id = c.id
                WHERE c.owner_user_id = ? OR m.user_id = ? OR c.visibility = 'institutional'
                ORDER BY c.created_at DESC
                """,
                (user["id"], user["id"]),
            )
        ]


def get_course(course_id: str) -> dict[str, Any] | None:
    with db() as conn:
        return row_to_dict(conn.execute("SELECT * FROM courses WHERE id = ?", (course_id,)).fetchone())


def update_course_status(course_id: str, status: str) -> dict[str, Any] | None:
    with db() as conn:
        conn.execute("UPDATE courses SET status = ? WHERE id = ?", (status, course_id))
    return get_course(course_id)


def create_artifact(course_id: str, kind: str, title: str, payload: dict[str, Any], status: str = "draft") -> dict[str, Any]:
    artifact_id = new_id("art")
    created_at = utcnow()
    with db() as conn:
        conn.execute(
            """
            INSERT INTO artifacts (id, course_id, kind, title, payload, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (artifact_id, course_id, kind, title, dumps(payload), status, created_at),
        )
    return {
        "id": artifact_id,
        "course_id": course_id,
        "kind": kind,
        "title": title,
        "payload": payload,
        "status": status,
        "created_at": created_at,
    }


def list_artifacts(course_id: str | None = None) -> list[dict[str, Any]]:
    with db() as conn:
        if course_id:
            rows = conn.execute("SELECT * FROM artifacts WHERE course_id = ? ORDER BY created_at DESC", (course_id,))
        else:
            rows = conn.execute("SELECT * FROM artifacts ORDER BY created_at DESC")
        result = []
        for row in rows:
            item = dict(row)
            item["payload"] = loads(item["payload"], {})
            result.append(item)
        return result


def create_approval(
    artifact_id: str,
    course_id: str,
    action: str,
    connector: str,
    payload: dict[str, Any],
    status: str = "pending",
    risk: str | None = None,
    requires_second_review: bool | None = None,
) -> dict[str, Any]:
    policy = payload.get("_edupilot_policy", {}) if isinstance(payload, dict) else {}
    risk = risk or policy.get("risk", "medium")
    requires_second_review = bool(requires_second_review if requires_second_review is not None else risk == "high")
    approval_id = new_id("appr")
    created_at = utcnow()
    with db() as conn:
        conn.execute(
            """
            INSERT INTO approvals (id, artifact_id, course_id, action, connector, status, payload, result, created_at, risk, requires_second_review)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (approval_id, artifact_id, course_id, action, connector, status, dumps(payload), None, created_at, risk, int(requires_second_review)),
        )
    return get_approval(approval_id) or {}


def list_approvals(status: str | None = None) -> list[dict[str, Any]]:
    with db() as conn:
        if status:
            rows = conn.execute("SELECT * FROM approvals WHERE status = ? ORDER BY created_at DESC", (status,))
        else:
            rows = conn.execute("SELECT * FROM approvals ORDER BY created_at DESC")
        result = []
        for row in rows:
            item = dict(row)
            item["payload"] = loads(item["payload"], {})
            item["result"] = loads(item["result"], None)
            result.append(item)
        return result


def get_approval(approval_id: str) -> dict[str, Any] | None:
    with db() as conn:
        row = conn.execute("SELECT * FROM approvals WHERE id = ?", (approval_id,)).fetchone()
    item = row_to_dict(row)
    if item:
        item["payload"] = loads(item["payload"], {})
        item["result"] = loads(item["result"], None)
    return item


def decide_approval(approval_id: str, status: str, decided_by: str, result: dict[str, Any] | None = None) -> dict[str, Any] | None:
    decided_at = utcnow()
    reviewer_note = None
    if result:
        reviewer_note = result.get("note")
    with db() as conn:
        conn.execute(
            """
            UPDATE approvals
            SET status = ?, decided_at = ?, decided_by = ?, result = COALESCE(?, result), reviewer_note = COALESCE(?, reviewer_note)
            WHERE id = ?
            """,
            (status, decided_at, decided_by, dumps(result) if result is not None else None, reviewer_note, approval_id),
        )
    return get_approval(approval_id)


def mark_approval_result(approval_id: str, status: str, result: dict[str, Any]) -> dict[str, Any] | None:
    with db() as conn:
        conn.execute(
            "UPDATE approvals SET status = ?, result = ? WHERE id = ?",
            (status, dumps(result), approval_id),
        )
    return get_approval(approval_id)


def create_lms_connection(owner_user_id: str, connector: str, label: str, base_url: str = "", secrets_present: bool = False, status: str = "disabled") -> dict[str, Any]:
    now = utcnow()
    connection_id = new_id("conn")
    with db() as conn:
        conn.execute(
            """
            INSERT INTO lms_connections (id, owner_user_id, connector, label, base_url, status, secrets_present, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (connection_id, owner_user_id, connector, label, base_url, status, int(secrets_present), now, now),
        )
    return get_lms_connection(connection_id) or {}


def get_lms_connection(connection_id: str) -> dict[str, Any] | None:
    with db() as conn:
        return row_to_dict(conn.execute("SELECT * FROM lms_connections WHERE id = ?", (connection_id,)).fetchone())


def list_lms_connections(owner_user_id: str | None = None) -> list[dict[str, Any]]:
    with db() as conn:
        if owner_user_id:
            rows = conn.execute("SELECT * FROM lms_connections WHERE owner_user_id = ? ORDER BY created_at DESC", (owner_user_id,))
        else:
            rows = conn.execute("SELECT * FROM lms_connections ORDER BY created_at DESC")
        return [dict(row) for row in rows]


def append_course_syllabus(course_id: str, addition: str) -> dict[str, Any] | None:
    existing = get_course(course_id)
    if not existing:
        return None
    merged = (existing.get("syllabus") or "").strip()
    if addition.strip():
        merged = (merged + "\n\n" + addition.strip()).strip()
    with db() as conn:
        conn.execute("UPDATE courses SET syllabus = ? WHERE id = ?", (merged, course_id))
    return get_course(course_id)


def create_course_source(course_id: str, filename: str, content_type: str, extracted_text: str, extraction_status: str) -> dict[str, Any]:
    source_id = new_id("src")
    created_at = utcnow()
    with db() as conn:
        conn.execute(
            """
            INSERT INTO course_sources (id, course_id, filename, content_type, extracted_text, extraction_status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (source_id, course_id, filename, content_type, extracted_text, extraction_status, created_at),
        )
    return {
        "id": source_id,
        "course_id": course_id,
        "filename": filename,
        "content_type": content_type,
        "extracted_text": extracted_text,
        "extraction_status": extraction_status,
        "created_at": created_at,
    }


def list_course_sources(course_id: str) -> list[dict[str, Any]]:
    with db() as conn:
        return [
            dict(row)
            for row in conn.execute(
                "SELECT * FROM course_sources WHERE course_id = ? ORDER BY created_at DESC",
                (course_id,),
            )
        ]
