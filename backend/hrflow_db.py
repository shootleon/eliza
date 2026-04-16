from __future__ import annotations

import json
import os
import re
import sqlite3
from pathlib import Path

from hrflow_bot import (
    DEFAULT_COMPANY_SETTINGS,
    ParsedMessage,
    display_timestamp,
    normalize_text,
    now_iso,
)
from hrflow_demo_data import (
    SEED_ABSENCES,
    SEED_ACCIDENTS,
    SEED_CONGES,
    SEED_DOCUMENTS,
    SEED_EMPLOYEES,
    SEED_LOGS,
    SEED_PLAINTES,
    SEED_RDV,
    SEED_TELEWORK,
)


ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent


def get_db_path() -> Path:
    raw_path = Path(os.getenv("HRFLOW_DB_PATH", "data/hrflow_sql.db"))
    if raw_path.is_absolute():
        return raw_path
    return PROJECT_ROOT / raw_path


def get_connection() -> sqlite3.Connection:
    db_path = get_db_path()
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA journal_mode=MEMORY")
    connection.execute("PRAGMA synchronous=OFF")
    return connection


def initialize_database() -> None:
    with get_connection() as connection:
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                initials TEXT NOT NULL,
                department TEXT NOT NULL,
                role TEXT NOT NULL,
                color TEXT NOT NULL,
                text_color TEXT NOT NULL,
                solde INTEGER NOT NULL,
                phone TEXT,
                discord_user_id TEXT,
                discord_username TEXT
            );

            CREATE TABLE IF NOT EXISTS leave_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_name TEXT NOT NULL,
                debut TEXT NOT NULL,
                fin TEXT NOT NULL,
                duree INTEGER NOT NULL,
                solde INTEGER NOT NULL,
                status TEXT NOT NULL,
                date TEXT NOT NULL,
                source TEXT NOT NULL,
                sender_phone TEXT,
                raw_message TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS absence_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_name TEXT NOT NULL,
                date TEXT NOT NULL,
                type TEXT NOT NULL,
                motif TEXT NOT NULL,
                justificatif INTEGER NOT NULL,
                status TEXT NOT NULL,
                source TEXT NOT NULL,
                sender_phone TEXT,
                raw_message TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS document_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_name TEXT NOT NULL,
                document_type TEXT NOT NULL,
                date TEXT NOT NULL,
                status TEXT NOT NULL,
                source TEXT NOT NULL,
                sender_phone TEXT,
                raw_message TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_name TEXT NOT NULL,
                date TEXT NOT NULL,
                heure TEXT NOT NULL,
                motif TEXT NOT NULL,
                status TEXT NOT NULL,
                source TEXT NOT NULL,
                sender_phone TEXT,
                raw_message TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS telework_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_name TEXT NOT NULL,
                requested_days INTEGER NOT NULL,
                requested_dates TEXT NOT NULL,
                policy_max_days INTEGER NOT NULL,
                policy_compliant INTEGER NOT NULL,
                status TEXT NOT NULL,
                date TEXT NOT NULL,
                source TEXT NOT NULL,
                sender_phone TEXT,
                raw_message TEXT,
                secure_document_count INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS accident_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_name TEXT NOT NULL,
                date TEXT NOT NULL,
                heure TEXT NOT NULL,
                description TEXT NOT NULL,
                severity TEXT NOT NULL,
                justificatif INTEGER NOT NULL,
                secure_document_count INTEGER NOT NULL DEFAULT 0,
                status TEXT NOT NULL,
                source TEXT NOT NULL,
                sender_phone TEXT,
                raw_message TEXT,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                heure TEXT NOT NULL,
                message TEXT NOT NULL,
                status TEXT NOT NULL,
                source TEXT NOT NULL,
                sender_phone TEXT,
                raw_message TEXT,
                is_anonymous INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_phone TEXT NOT NULL,
                employee_name TEXT NOT NULL,
                intent TEXT NOT NULL,
                message_text TEXT NOT NULL,
                interpreted_data TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS secure_documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                employee_name TEXT NOT NULL,
                file_name TEXT NOT NULL,
                content_type TEXT,
                size_bytes INTEGER NOT NULL,
                content BLOB NOT NULL,
                related_intent TEXT NOT NULL,
                related_table TEXT NOT NULL,
                related_record_id INTEGER NOT NULL,
                source TEXT NOT NULL,
                sender_phone TEXT,
                is_sensitive INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS company_settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS pending_confirmations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                sender_id TEXT NOT NULL,
                employee_name TEXT NOT NULL,
                intent TEXT NOT NULL,
                source TEXT NOT NULL,
                confirmation_text TEXT NOT NULL,
                final_reply_text TEXT NOT NULL,
                summary_text TEXT NOT NULL,
                interpreted_data TEXT NOT NULL,
                created_at TEXT NOT NULL,
                UNIQUE(sender_id, source)
            );

            CREATE TABLE IF NOT EXISTS pending_confirmation_documents (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                confirmation_id INTEGER NOT NULL,
                file_name TEXT NOT NULL,
                content_type TEXT,
                size_bytes INTEGER NOT NULL,
                content BLOB NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                action TEXT NOT NULL,
                detail TEXT NOT NULL,
                par TEXT NOT NULL
            );
            """
        )

    seed_database()


def ensure_column(connection: sqlite3.Connection, table_name: str, column_name: str, column_definition: str) -> None:
    columns = {row["name"] for row in connection.execute(f"PRAGMA table_info({table_name})")}
    if column_name in columns:
        return
    connection.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_definition}")


def table_is_empty(connection: sqlite3.Connection, table_name: str) -> bool:
    row = connection.execute(f"SELECT COUNT(*) AS count FROM {table_name}").fetchone()
    return row["count"] == 0


def _serialize_setting_value(value) -> str:
    if isinstance(value, bool):
        return "1" if value else "0"
    return str(value)


def _parse_setting_value(key: str, value: str):
    if key in {"telework_max_days_per_week", "pass_navigo_coverage_percent"}:
        return int(value)
    if key == "pass_navigo_enabled":
        return str(value).strip().lower() in {"1", "true", "yes", "on"}
    return value


def bootstrap_company_settings(connection: sqlite3.Connection) -> None:
    for key, value in DEFAULT_COMPANY_SETTINGS.items():
        connection.execute(
            """
            INSERT INTO company_settings (key, value, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(key) DO NOTHING
            """,
            (key, _serialize_setting_value(value), now_iso()),
        )


def demo_file_name(employee_name: str, suffix: str = "pdf") -> str:
    slug = normalize_text(employee_name).replace(" ", "_")
    return f"{slug}.{suffix}"


def build_demo_pdf_bytes(title: str) -> bytes:
    safe_title = (
        normalize_text(title)
        .replace("\\", "\\\\")
        .replace("(", "\\(")
        .replace(")", "\\)")
    )
    stream = f"BT /F1 12 Tf 36 120 Td ({safe_title}) Tj ET"
    stream_bytes = stream.encode("ascii")

    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        (
            b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 300 180] "
            b"/Resources << /Font << /F1 5 0 R >> >> /Contents 4 0 R >>\nendobj\n"
        ),
        b"4 0 obj\n<< /Length " + str(len(stream_bytes)).encode("ascii") + b" >>\nstream\n" + stream_bytes + b"\nendstream\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
    ]

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_offset = len(pdf)
    pdf.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    pdf.extend(
        (
            f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_offset}\n%%EOF\n"
        ).encode("ascii")
    )
    return bytes(pdf)


def seed_demo_secure_documents(connection: sqlite3.Connection) -> None:
    if not table_is_empty(connection, "secure_documents"):
        return

    payslips = connection.execute(
        """
        SELECT id, employee_name, document_type
        FROM document_requests
        WHERE status = 'sent' AND lower(document_type) LIKE 'fiche de paie%'
        ORDER BY id
        """
    ).fetchall()

    for row in payslips:
        content = build_demo_pdf_bytes(f"{row['employee_name']} - {row['document_type']}")
        connection.execute(
            """
            INSERT INTO secure_documents
            (
                employee_name, file_name, content_type, size_bytes, content, related_intent,
                related_table, related_record_id, source, sender_phone, is_sensitive, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                row["employee_name"],
                demo_file_name(row["employee_name"]),
                "application/pdf",
                len(content),
                content,
                "document_request",
                "document_requests",
                row["id"],
                "seed",
                "",
                1,
                now_iso(),
            ),
        )

    accident_docs = connection.execute(
        """
        SELECT id, employee_name, description
        FROM accident_reports
        WHERE justificatif = 1
        ORDER BY id
        """
    ).fetchall()

    for row in accident_docs:
        content = build_demo_pdf_bytes(f"Justificatif accident - {row['employee_name']}")
        connection.execute(
            """
            INSERT INTO secure_documents
            (
                employee_name, file_name, content_type, size_bytes, content, related_intent,
                related_table, related_record_id, source, sender_phone, is_sensitive, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                row["employee_name"],
                f"justificatif_{demo_file_name(row['employee_name'])}",
                "application/pdf",
                len(content),
                content,
                "accident_report",
                "accident_reports",
                row["id"],
                "seed",
                "",
                1,
                now_iso(),
            ),
        )

    connection.execute(
        """
        UPDATE document_requests
        SET secure_document_count = (
            SELECT COUNT(*)
            FROM secure_documents sd
            WHERE sd.related_table = 'document_requests' AND sd.related_record_id = document_requests.id
        )
        """
    )
    connection.execute(
        """
        UPDATE accident_reports
        SET secure_document_count = (
            SELECT COUNT(*)
            FROM secure_documents sd
            WHERE sd.related_table = 'accident_reports' AND sd.related_record_id = accident_reports.id
        )
        """
    )


def seed_database() -> None:
    with get_connection() as connection:
        ensure_column(connection, "employees", "discord_user_id", "TEXT")
        ensure_column(connection, "employees", "discord_username", "TEXT")
        ensure_column(connection, "leave_requests", "leave_type", "TEXT NOT NULL DEFAULT 'annual'")
        ensure_column(connection, "leave_requests", "policy_note", "TEXT NOT NULL DEFAULT ''")
        ensure_column(connection, "leave_requests", "secure_document_count", "INTEGER NOT NULL DEFAULT 0")
        ensure_column(connection, "absence_reports", "secure_document_count", "INTEGER NOT NULL DEFAULT 0")
        ensure_column(connection, "document_requests", "request_category", "TEXT NOT NULL DEFAULT 'document'")
        ensure_column(connection, "document_requests", "details", "TEXT NOT NULL DEFAULT ''")
        ensure_column(connection, "document_requests", "policy_note", "TEXT NOT NULL DEFAULT ''")
        ensure_column(connection, "document_requests", "secure_document_count", "INTEGER NOT NULL DEFAULT 0")
        bootstrap_company_settings(connection)

        if table_is_empty(connection, "employees"):
            connection.executemany(
                """
                INSERT INTO employees
                (id, name, initials, department, role, color, text_color, solde, phone, discord_user_id, discord_username)
                VALUES
                (:id, :name, :initials, :department, :role, :color, :text_color, :solde, :phone, :discord_user_id, :discord_username)
                """,
                SEED_EMPLOYEES,
            )
        else:
            sync_employee_directory(connection)

        if table_is_empty(connection, "leave_requests"):
            connection.executemany(
                """
                INSERT INTO leave_requests
                (
                    employee_name, debut, fin, duree, solde, status, date, source, sender_phone,
                    raw_message, leave_type, policy_note, secure_document_count, created_at
                )
                VALUES (
                    :employee_name, :debut, :fin, :duree, :solde, :status, :date, :source, :sender_phone,
                    :raw_message, :leave_type, :policy_note, :secure_document_count, :created_at
                )
                """,
                [
                    {
                        **item,
                        "leave_type": item.get("leave_type", "annual"),
                        "policy_note": item.get("policy_note", ""),
                        "secure_document_count": item.get("secure_document_count", 0),
                        "created_at": now_iso(),
                    }
                    for item in SEED_CONGES
                ],
            )

        if table_is_empty(connection, "absence_reports"):
            connection.executemany(
                """
                INSERT INTO absence_reports
                (
                    employee_name, date, type, motif, justificatif, secure_document_count, status,
                    source, sender_phone, raw_message, created_at
                )
                VALUES (
                    :employee_name, :date, :type, :motif, :justificatif, :secure_document_count, :status,
                    :source, :sender_phone, :raw_message, :created_at
                )
                """,
                [
                    {
                        **item,
                        "secure_document_count": item.get("secure_document_count", 0),
                        "created_at": now_iso(),
                    }
                    for item in SEED_ABSENCES
                ],
            )

        if table_is_empty(connection, "document_requests"):
            connection.executemany(
                """
                INSERT INTO document_requests
                (
                    employee_name, document_type, request_category, details, date, status, source,
                    sender_phone, raw_message, policy_note, secure_document_count, created_at
                )
                VALUES (
                    :employee_name, :document_type, :request_category, :details, :date, :status, :source,
                    :sender_phone, :raw_message, :policy_note, :secure_document_count, :created_at
                )
                """,
                [
                    {
                        **item,
                        "request_category": item.get("request_category", "document"),
                        "details": item.get("details", item.get("document_type", "")),
                        "policy_note": item.get("policy_note", ""),
                        "secure_document_count": item.get("secure_document_count", 0),
                        "created_at": now_iso(),
                    }
                    for item in SEED_DOCUMENTS
                ],
            )

        if table_is_empty(connection, "appointments"):
            connection.executemany(
                """
                INSERT INTO appointments
                (employee_name, date, heure, motif, status, source, sender_phone, raw_message, created_at)
                VALUES (:employee_name, :date, :heure, :motif, :status, :source, :sender_phone, :raw_message, :created_at)
                """,
                [{**item, "created_at": now_iso()} for item in SEED_RDV],
            )

        if table_is_empty(connection, "telework_requests"):
            connection.executemany(
                """
                INSERT INTO telework_requests
                (
                    employee_name, requested_days, requested_dates, policy_max_days, policy_compliant,
                    status, date, source, sender_phone, raw_message, secure_document_count, created_at
                )
                VALUES (
                    :employee_name, :requested_days, :requested_dates, :policy_max_days, :policy_compliant,
                    :status, :date, :source, :sender_phone, :raw_message, :secure_document_count, :created_at
                )
                """,
                [{**item, "created_at": now_iso()} for item in SEED_TELEWORK],
            )

        if table_is_empty(connection, "accident_reports"):
            connection.executemany(
                """
                INSERT INTO accident_reports
                (
                    employee_name, date, heure, description, severity, justificatif,
                    secure_document_count, status, source, sender_phone, raw_message, created_at
                )
                VALUES (
                    :employee_name, :date, :heure, :description, :severity, :justificatif,
                    :secure_document_count, :status, :source, :sender_phone, :raw_message, :created_at
                )
                """,
                [{**item, "created_at": now_iso()} for item in SEED_ACCIDENTS],
            )

        if table_is_empty(connection, "complaints"):
            connection.executemany(
                """
                INSERT INTO complaints
                (date, heure, message, status, source, sender_phone, raw_message, is_anonymous, created_at)
                VALUES (:date, :heure, :message, :status, :source, :sender_phone, :raw_message, :is_anonymous, :created_at)
                """,
                [{**item, "created_at": now_iso()} for item in SEED_PLAINTES],
            )

        if table_is_empty(connection, "logs"):
            connection.executemany(
                """
                INSERT INTO logs (timestamp, action, detail, par)
                VALUES (:timestamp, :action, :detail, :par)
                """,
                SEED_LOGS,
            )

        seed_demo_secure_documents(connection)


def _insert_log_row(connection: sqlite3.Connection, action: str, detail: str, actor: str) -> None:
    connection.execute(
        "INSERT INTO logs (timestamp, action, detail, par) VALUES (?, ?, ?, ?)",
        (display_timestamp(), action, detail, actor),
    )


def insert_log(action: str, detail: str, actor: str = "Systeme") -> None:
    with get_connection() as connection:
        _insert_log_row(connection, action, detail, actor)


def load_company_settings() -> dict:
    with get_connection() as connection:
        bootstrap_company_settings(connection)
        rows = connection.execute("SELECT key, value FROM company_settings").fetchall()

    settings = dict(DEFAULT_COMPANY_SETTINGS)
    for row in rows:
        settings[row["key"]] = _parse_setting_value(row["key"], row["value"])
    return settings


def update_company_settings(changes: dict, actor: str = "Sophie Dupont") -> dict:
    allowed_keys = set(DEFAULT_COMPANY_SETTINGS)
    with get_connection() as connection:
        bootstrap_company_settings(connection)
        for key, value in changes.items():
            if key not in allowed_keys:
                continue
            connection.execute(
                """
                INSERT INTO company_settings (key, value, updated_at)
                VALUES (?, ?, ?)
                ON CONFLICT(key) DO UPDATE SET value = excluded.value, updated_at = excluded.updated_at
                """,
                (key, _serialize_setting_value(value), now_iso()),
            )
            _insert_log_row(connection, "Politique mise a jour", f"{key} = {value}", actor)
    return load_company_settings()


def save_pending_confirmation(parsed: ParsedMessage, documents: list[dict] | None = None) -> int:
    documents = documents or []
    with get_connection() as connection:
        existing = connection.execute(
            "SELECT id FROM pending_confirmations WHERE sender_id = ? AND source = ?",
            (parsed.sender_id, parsed.source),
        ).fetchone()

        if existing:
            confirmation_id = existing["id"]
            connection.execute(
                """
                UPDATE pending_confirmations
                SET employee_name = ?, intent = ?, confirmation_text = ?, final_reply_text = ?,
                    summary_text = ?, interpreted_data = ?, created_at = ?
                WHERE id = ?
                """,
                (
                    parsed.employee_name,
                    parsed.intent,
                    parsed.confirmation_text,
                    parsed.final_reply_text,
                    parsed.summary_text,
                    json.dumps(parsed.interpreted_data, ensure_ascii=True),
                    now_iso(),
                    confirmation_id,
                ),
            )
            connection.execute(
                "DELETE FROM pending_confirmation_documents WHERE confirmation_id = ?",
                (confirmation_id,),
            )
        else:
            cursor = connection.execute(
                """
                INSERT INTO pending_confirmations
                (sender_id, employee_name, intent, source, confirmation_text, final_reply_text, summary_text, interpreted_data, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    parsed.sender_id,
                    parsed.employee_name,
                    parsed.intent,
                    parsed.source,
                    parsed.confirmation_text,
                    parsed.final_reply_text,
                    parsed.summary_text,
                    json.dumps(parsed.interpreted_data, ensure_ascii=True),
                    now_iso(),
                ),
            )
            confirmation_id = cursor.lastrowid

        if documents:
            connection.executemany(
                """
                INSERT INTO pending_confirmation_documents
                (confirmation_id, file_name, content_type, size_bytes, content, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                [
                    (
                        confirmation_id,
                        document["file_name"],
                        document.get("content_type", "application/octet-stream"),
                        int(document.get("size_bytes", len(document.get("content", b"")))),
                        document.get("content", b""),
                        now_iso(),
                    )
                    for document in documents
                ],
            )

    return confirmation_id


def get_pending_confirmation(sender_id: str, source: str) -> dict | None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM pending_confirmations WHERE sender_id = ? AND source = ?",
            (sender_id, source),
        ).fetchone()
        if not row:
            return None
        documents = connection.execute(
            """
            SELECT file_name, content_type, size_bytes, content
            FROM pending_confirmation_documents
            WHERE confirmation_id = ?
            ORDER BY id
            """,
            (row["id"],),
        ).fetchall()

    payload = dict(row)
    payload["interpreted_data"] = json.loads(payload["interpreted_data"])
    payload["documents"] = [
        {
            "file_name": document["file_name"],
            "content_type": document["content_type"],
            "size_bytes": document["size_bytes"],
            "content": document["content"],
        }
        for document in documents
    ]
    return payload


def clear_pending_confirmation(sender_id: str, source: str) -> None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT id FROM pending_confirmations WHERE sender_id = ? AND source = ?",
            (sender_id, source),
        ).fetchone()
        if not row:
            return
        connection.execute(
            "DELETE FROM pending_confirmation_documents WHERE confirmation_id = ?",
            (row["id"],),
        )
        connection.execute(
            "DELETE FROM pending_confirmations WHERE id = ?",
            (row["id"],),
        )


def sync_employee_directory(connection: sqlite3.Connection) -> None:
    for employee in SEED_EMPLOYEES:
        connection.execute(
            """
            UPDATE employees
            SET
                phone = CASE WHEN phone IS NULL OR phone = '' THEN ? ELSE phone END,
                discord_username = CASE
                    WHEN discord_username IS NULL OR discord_username = '' THEN ?
                    ELSE discord_username
                END
            WHERE id = ?
            """,
            (
                employee.get("phone", ""),
                employee.get("discord_username", ""),
                employee["id"],
            ),
        )


def load_employees() -> list[dict]:
    with get_connection() as connection:
        rows = connection.execute("SELECT * FROM employees ORDER BY id").fetchall()
    return [dict(row) for row in rows]


def get_employee_by_discord_user(discord_user_id: str) -> dict | None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM employees WHERE discord_user_id = ?",
            (discord_user_id,),
        ).fetchone()
    return dict(row) if row else None


def link_discord_user(employee_query: str, discord_user_id: str, discord_username: str) -> dict | None:
    normalized_query = normalize_text(employee_query)
    matches = [
        employee
        for employee in load_employees()
        if normalize_text(employee.get("name", "")) == normalized_query
        or normalized_query in normalize_text(employee.get("name", ""))
    ]
    if len(matches) != 1:
        return None

    employee = matches[0]
    with get_connection() as connection:
        connection.execute(
            "UPDATE employees SET discord_user_id = NULL WHERE discord_user_id = ? AND id != ?",
            (discord_user_id, employee["id"]),
        )
        connection.execute(
            """
            UPDATE employees
            SET discord_user_id = ?, discord_username = ?
            WHERE id = ?
            """,
            (discord_user_id, discord_username, employee["id"]),
        )
    insert_log("Compte Discord lie", employee["name"], "Discord")
    employee["discord_user_id"] = discord_user_id
    employee["discord_username"] = discord_username
    return employee


def store_chat_message(parsed: ParsedMessage, message_text: str) -> None:
    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO chat_messages
            (sender_phone, employee_name, intent, message_text, interpreted_data, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                parsed.sender_id,
                parsed.employee_name,
                parsed.intent,
                message_text,
                json.dumps(parsed.interpreted_data, ensure_ascii=True),
                "processed",
                now_iso(),
            ),
        )


def _store_secure_documents(
    connection: sqlite3.Connection,
    parsed: ParsedMessage,
    documents: list[dict],
    related_table: str,
    related_record_id: int,
) -> None:
    if not documents:
        return

    connection.executemany(
        """
        INSERT INTO secure_documents
        (
            employee_name, file_name, content_type, size_bytes, content, related_intent,
            related_table, related_record_id, source, sender_phone, is_sensitive, created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (
                parsed.employee_name,
                document["file_name"],
                document.get("content_type", "application/octet-stream"),
                int(document.get("size_bytes", len(document.get("content", b"")))),
                document.get("content", b""),
                parsed.intent,
                related_table,
                related_record_id,
                parsed.source,
                parsed.sender_id,
                1,
                now_iso(),
            )
            for document in documents
        ],
    )

    if related_table in {"leave_requests", "absence_reports", "document_requests", "telework_requests", "accident_reports"}:
        connection.execute(
            f"UPDATE {related_table} SET secure_document_count = ? WHERE id = ?",
            (len(documents), related_record_id),
        )


def create_hr_record(parsed: ParsedMessage, documents: list[dict] | None = None) -> dict | None:
    actor = parsed.source.replace("_", " ").title()
    payload = parsed.interpreted_data
    documents = documents or []

    with get_connection() as connection:
        if parsed.intent == "leave_request":
            cursor = connection.execute(
                """
                INSERT INTO leave_requests
                (
                    employee_name, debut, fin, duree, solde, status, date, source, sender_phone,
                    raw_message, leave_type, policy_note, secure_document_count, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    payload["employee_name"],
                    payload["debut"],
                    payload["fin"],
                    payload["duree"],
                    payload["solde"],
                    payload["status"],
                    payload["date"],
                    payload["source"],
                    parsed.sender_id,
                    payload["raw_message"],
                    payload.get("leave_type", "annual"),
                    payload.get("policy_note", ""),
                    len(documents),
                    now_iso(),
                ),
            )
            record_id = cursor.lastrowid
            _store_secure_documents(connection, parsed, documents, "leave_requests", record_id)
            leave_label = "Conge parental" if payload.get("leave_type") == "parental" else "Conge"
            _insert_log_row(connection, "Demande recue", f"{payload['employee_name']} - {leave_label}", actor)
            return {"table": "leave_requests", "id": record_id}

        if parsed.intent == "telework_request":
            cursor = connection.execute(
                """
                INSERT INTO telework_requests
                (
                    employee_name, requested_days, requested_dates, policy_max_days, policy_compliant,
                    status, date, source, sender_phone, raw_message, secure_document_count, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    payload["employee_name"],
                    payload["requested_days"],
                    payload["requested_dates"],
                    payload["policy_max_days"],
                    int(payload["policy_compliant"]),
                    payload["status"],
                    payload["date"],
                    payload["source"],
                    parsed.sender_id,
                    payload["raw_message"],
                    len(documents),
                    now_iso(),
                ),
            )
            record_id = cursor.lastrowid
            _store_secure_documents(connection, parsed, documents, "telework_requests", record_id)
            _insert_log_row(connection, "Teletravail demande", payload["employee_name"], actor)
            return {"table": "telework_requests", "id": record_id}

        if parsed.intent == "absence_report":
            cursor = connection.execute(
                """
                INSERT INTO absence_reports
                (
                    employee_name, date, type, motif, justificatif, secure_document_count, status,
                    source, sender_phone, raw_message, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    payload["employee_name"],
                    payload["date"],
                    payload["type"],
                    payload["motif"],
                    int(payload["justificatif"]),
                    len(documents),
                    payload["status"],
                    payload["source"],
                    parsed.sender_id,
                    payload["raw_message"],
                    now_iso(),
                ),
            )
            record_id = cursor.lastrowid
            _store_secure_documents(connection, parsed, documents, "absence_reports", record_id)
            _insert_log_row(connection, "Signalement recu", f"{payload['employee_name']} - {payload['type']}", actor)
            return {"table": "absence_reports", "id": record_id}

        if parsed.intent == "accident_report":
            cursor = connection.execute(
                """
                INSERT INTO accident_reports
                (
                    employee_name, date, heure, description, severity, justificatif,
                    secure_document_count, status, source, sender_phone, raw_message, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    payload["employee_name"],
                    payload["date"],
                    payload["heure"],
                    payload["description"],
                    payload["severity"],
                    int(payload["justificatif"]),
                    len(documents),
                    payload["status"],
                    payload["source"],
                    parsed.sender_id,
                    payload["raw_message"],
                    now_iso(),
                ),
            )
            record_id = cursor.lastrowid
            _store_secure_documents(connection, parsed, documents, "accident_reports", record_id)
            _insert_log_row(connection, "Accident du travail", payload["employee_name"], actor)
            return {"table": "accident_reports", "id": record_id}

        if parsed.intent == "document_request":
            cursor = connection.execute(
                """
                INSERT INTO document_requests
                (
                    employee_name, document_type, request_category, details, date, status, source,
                    sender_phone, raw_message, policy_note, secure_document_count, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    payload["employee_name"],
                    payload["document_type"],
                    payload.get("request_category", "document"),
                    payload.get("details", ""),
                    payload["date"],
                    payload["status"],
                    payload["source"],
                    parsed.sender_id,
                    payload["raw_message"],
                    payload.get("policy_note", ""),
                    len(documents),
                    now_iso(),
                ),
            )
            record_id = cursor.lastrowid
            _store_secure_documents(connection, parsed, documents, "document_requests", record_id)
            _insert_log_row(connection, "Document demande", f"{payload['employee_name']} - {payload['document_type']}", actor)
            return {"table": "document_requests", "id": record_id}

        if parsed.intent == "appointment_request":
            cursor = connection.execute(
                """
                INSERT INTO appointments
                (employee_name, date, heure, motif, status, source, sender_phone, raw_message, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    payload["employee_name"],
                    payload["date"],
                    payload["heure"],
                    payload["motif"],
                    payload["status"],
                    payload["source"],
                    parsed.sender_id,
                    payload["raw_message"],
                    now_iso(),
                ),
            )
            _insert_log_row(connection, "Rendez-vous demande", payload["employee_name"], actor)
            return {"table": "appointments", "id": cursor.lastrowid}

        if parsed.intent == "complaint":
            cursor = connection.execute(
                """
                INSERT INTO complaints
                (date, heure, message, status, source, sender_phone, raw_message, is_anonymous, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    payload["date"],
                    payload["heure"],
                    payload["message"],
                    payload["status"],
                    payload["source"],
                    parsed.sender_id,
                    payload["raw_message"],
                    int(payload["is_anonymous"]),
                    now_iso(),
                ),
            )
            detail = payload["message"][:60].strip()
            _insert_log_row(connection, "Plainte recue", detail, actor)
            return {"table": "complaints", "id": cursor.lastrowid}

    return None


def bootstrap_admin_data() -> dict:
    with get_connection() as connection:
        employees = [
            {
                "id": row["id"],
                "name": row["name"],
                "initials": row["initials"],
                "department": row["department"],
                "role": row["role"],
                "color": row["color"],
                "textColor": row["text_color"],
                "solde": row["solde"],
                "phone": row["phone"],
                "discordUserId": row["discord_user_id"],
                "discordUsername": row["discord_username"],
            }
            for row in connection.execute("SELECT * FROM employees ORDER BY id")
        ]
        conges = [
            {
                "id": row["id"],
                "employee": row["employee_name"],
                "debut": row["debut"],
                "fin": row["fin"],
                "duree": row["duree"],
                "solde": row["solde"],
                "type": row["leave_type"],
                "status": row["status"],
                "date": row["date"],
                "policyNote": row["policy_note"],
                "documents": row["secure_document_count"],
            }
            for row in connection.execute("SELECT * FROM leave_requests ORDER BY id DESC")
        ]
        absences = [
            {
                "id": row["id"],
                "employee": row["employee_name"],
                "date": row["date"],
                "type": row["type"],
                "motif": row["motif"],
                "justificatif": bool(row["justificatif"]),
                "documents": row["secure_document_count"],
                "status": row["status"],
            }
            for row in connection.execute("SELECT * FROM absence_reports ORDER BY id DESC")
        ]
        accidents = [
            {
                "id": row["id"],
                "employee": row["employee_name"],
                "date": row["date"],
                "heure": row["heure"],
                "description": row["description"],
                "severity": row["severity"],
                "justificatif": bool(row["justificatif"]),
                "documents": row["secure_document_count"],
                "status": row["status"],
            }
            for row in connection.execute("SELECT * FROM accident_reports ORDER BY id DESC")
        ]
        teletravail = [
            {
                "id": row["id"],
                "employee": row["employee_name"],
                "requestedDays": row["requested_days"],
                "requestedDates": row["requested_dates"],
                "policyMaxDays": row["policy_max_days"],
                "policyCompliant": bool(row["policy_compliant"]),
                "documents": row["secure_document_count"],
                "status": row["status"],
                "date": row["date"],
            }
            for row in connection.execute("SELECT * FROM telework_requests ORDER BY id DESC")
        ]
        documents = [
            {
                "id": row["id"],
                "employee": row["employee_name"],
                "type": row["document_type"],
                "category": row["request_category"],
                "details": row["details"],
                "date": row["date"],
                "policyNote": row["policy_note"],
                "documents": row["secure_document_count"],
                "status": row["status"],
            }
            for row in connection.execute("SELECT * FROM document_requests ORDER BY id DESC")
        ]
        secure_documents = [
            {
                "id": row["id"],
                "employee": row["employee_name"],
                "fileName": row["file_name"],
                "contentType": row["content_type"] or "application/octet-stream",
                "sizeBytes": row["size_bytes"],
                "relatedIntent": row["related_intent"],
                "relatedTable": row["related_table"],
                "relatedRecordId": row["related_record_id"],
                "uploadedAt": row["created_at"],
                "downloadUrl": f"/api/admin/secure-documents/{row['id']}/download",
            }
            for row in connection.execute("SELECT * FROM secure_documents ORDER BY id DESC LIMIT 100")
        ]
        rendez_vous = [
            {
                "id": row["id"],
                "employee": row["employee_name"],
                "date": row["date"],
                "heure": row["heure"],
                "motif": row["motif"],
                "status": row["status"],
            }
            for row in connection.execute("SELECT * FROM appointments ORDER BY id DESC")
        ]
        plaintes = [
            {
                "id": row["id"],
                "date": row["date"],
                "heure": row["heure"],
                "message": row["message"],
                "status": row["status"],
            }
            for row in connection.execute("SELECT * FROM complaints ORDER BY id DESC")
        ]
        logs = [dict(row) for row in connection.execute("SELECT * FROM logs ORDER BY id DESC LIMIT 50")]
        settings_rows = connection.execute("SELECT key, value FROM company_settings").fetchall()

    settings = dict(DEFAULT_COMPANY_SETTINGS)
    for row in settings_rows:
        settings[row["key"]] = _parse_setting_value(row["key"], row["value"])

    return {
        "employees": employees,
        "conges": conges,
        "absences": absences,
        "accidents": accidents,
        "teletravail": teletravail,
        "documents": documents,
        "secureDocuments": secure_documents,
        "rendezVous": rendez_vous,
        "plaintes": plaintes,
        "settings": settings,
        "logs": logs,
    }


def _resolve_notification_recipient(
    connection: sqlite3.Connection,
    employee_name: str,
    source: str,
    sender_phone: str | None,
) -> str | None:
    if source != "discord":
        return None

    sender_value = str(sender_phone or "").strip()
    if sender_value.isdigit():
        return sender_value

    row = connection.execute(
        "SELECT discord_user_id FROM employees WHERE name = ?",
        (employee_name,),
    ).fetchone()
    if row and row["discord_user_id"]:
        return str(row["discord_user_id"]).strip()
    return None


def _user_status_label(status: str) -> str:
    mapping = {
        "approved": "approuvee",
        "refused": "refusee",
        "pending": "mise en attente",
        "confirmed": "confirmee",
        "cancelled": "annulee",
        "sent": "traitee",
        "done": "traitee",
        "in_progress": "prise en charge",
        "closed": "cloturee",
    }
    return mapping.get(status, f"mise a jour ({status})")


def _build_notification_payload(discord_user_id: str | None, message: str | None) -> dict | None:
    if not discord_user_id or not message:
        return None
    return {"discord_user_id": discord_user_id, "message": message}


def update_leave_status(record_id: int, status: str) -> dict | None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT employee_name, debut, fin, source, sender_phone FROM leave_requests WHERE id = ?",
            (record_id,),
        ).fetchone()
        connection.execute(
            "UPDATE leave_requests SET status = ? WHERE id = ?",
            (status, record_id),
        )
        if row:
            discord_user_id = _resolve_notification_recipient(
                connection,
                row["employee_name"],
                row["source"],
                row["sender_phone"],
            )
    if row:
        insert_log(f"Conge {status}", row["employee_name"], "Sophie Dupont")
        return _build_notification_payload(
            discord_user_id,
            (
                f"Bonjour {row['employee_name']}, votre demande de conge du {row['debut']} au {row['fin']} "
                f"a ete {_user_status_label(status)}."
            ),
        )
    return None


def update_absence_status(record_id: int, status: str) -> dict | None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT employee_name, type, source, sender_phone FROM absence_reports WHERE id = ?",
            (record_id,),
        ).fetchone()
        connection.execute(
            "UPDATE absence_reports SET status = ? WHERE id = ?",
            (status, record_id),
        )
        if row:
            discord_user_id = _resolve_notification_recipient(
                connection,
                row["employee_name"],
                row["source"],
                row["sender_phone"],
            )
    if row:
        insert_log("Absence traitee", row["employee_name"], "Sophie Dupont")
        return _build_notification_payload(
            discord_user_id,
            (
                f"Bonjour {row['employee_name']}, votre signalement de {row['type'].lower()} "
                f"a ete {_user_status_label(status)}."
            ),
        )
    return None


def update_accident_status(record_id: int, status: str) -> dict | None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT employee_name, source, sender_phone FROM accident_reports WHERE id = ?",
            (record_id,),
        ).fetchone()
        connection.execute(
            "UPDATE accident_reports SET status = ? WHERE id = ?",
            (status, record_id),
        )
        if row:
            discord_user_id = _resolve_notification_recipient(
                connection,
                row["employee_name"],
                row["source"],
                row["sender_phone"],
            )
    if row:
        insert_log("Accident mis a jour", row["employee_name"], "Sophie Dupont")
        return _build_notification_payload(
            discord_user_id,
            (
                f"Bonjour {row['employee_name']}, votre signalement d'accident du travail "
                f"a ete {_user_status_label(status)}."
            ),
        )
    return None


def update_document_status(record_id: int, status: str) -> dict | None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT employee_name, document_type, source, sender_phone FROM document_requests WHERE id = ?",
            (record_id,),
        ).fetchone()
        connection.execute(
            "UPDATE document_requests SET status = ? WHERE id = ?",
            (status, record_id),
        )
        if row:
            discord_user_id = _resolve_notification_recipient(
                connection,
                row["employee_name"],
                row["source"],
                row["sender_phone"],
            )
    if row:
        insert_log("Document envoye", f"{row['employee_name']} - {row['document_type']}", "Sophie Dupont")
        return _build_notification_payload(
            discord_user_id,
            (
                f"Bonjour {row['employee_name']}, votre demande concernant {row['document_type']} "
                f"a ete {_user_status_label(status)}."
            ),
        )
    return None


def update_telework_status(record_id: int, status: str) -> dict | None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT employee_name, requested_dates, source, sender_phone FROM telework_requests WHERE id = ?",
            (record_id,),
        ).fetchone()
        connection.execute(
            "UPDATE telework_requests SET status = ? WHERE id = ?",
            (status, record_id),
        )
        if row:
            discord_user_id = _resolve_notification_recipient(
                connection,
                row["employee_name"],
                row["source"],
                row["sender_phone"],
            )
    if row:
        insert_log("Teletravail mis a jour", row["employee_name"], "Sophie Dupont")
        return _build_notification_payload(
            discord_user_id,
            (
                f"Bonjour {row['employee_name']}, votre demande de teletravail pour {row['requested_dates']} "
                f"a ete {_user_status_label(status)}."
            ),
        )
    return None


def update_appointment_status(record_id: int, status: str) -> dict | None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT employee_name, date, heure, source, sender_phone FROM appointments WHERE id = ?",
            (record_id,),
        ).fetchone()
        connection.execute(
            "UPDATE appointments SET status = ? WHERE id = ?",
            (status, record_id),
        )
        if row:
            discord_user_id = _resolve_notification_recipient(
                connection,
                row["employee_name"],
                row["source"],
                row["sender_phone"],
            )
    if row:
        insert_log("RDV mis a jour", row["employee_name"], "Sophie Dupont")
        return _build_notification_payload(
            discord_user_id,
            (
                f"Bonjour {row['employee_name']}, votre rendez-vous RH du {row['date']} a {row['heure']} "
                f"a ete {_user_status_label(status)}."
            ),
        )
    return None


def update_complaint_status(record_id: int, status: str) -> dict | None:
    with get_connection() as connection:
        connection.execute(
            "UPDATE complaints SET status = ? WHERE id = ?",
            (status, record_id),
        )
    insert_log("Plainte mise a jour", f"Ticket #{record_id}", "Sophie Dupont")
    return None


def get_secure_document(record_id: int) -> dict | None:
    with get_connection() as connection:
        row = connection.execute(
            "SELECT * FROM secure_documents WHERE id = ?",
            (record_id,),
        ).fetchone()
    return dict(row) if row else None


def _extract_payslip_query_tokens(query_text: str) -> list[str]:
    normalized = normalize_text(query_text)
    if not normalized:
        return []

    tokens = []
    for month in [
        "janv",
        "janvier",
        "fev",
        "fevr",
        "fevrier",
        "mars",
        "avr",
        "avril",
        "mai",
        "juin",
        "juil",
        "juillet",
        "aout",
        "sept",
        "septembre",
        "oct",
        "octobre",
        "nov",
        "novembre",
        "dec",
        "decembre",
    ]:
        if month in normalized:
            tokens.append(month)

    tokens.extend(re.findall(r"\b20\d{2}\b", normalized))
    return list(dict.fromkeys(tokens))


def get_latest_available_payslip(employee_name: str, query_text: str = "") -> dict | None:
    normalized_employee = normalize_text(employee_name)
    if not normalized_employee:
        return None

    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT
                sd.id,
                sd.file_name,
                sd.content_type,
                sd.size_bytes,
                sd.content,
                sd.created_at AS secure_created_at,
                dr.id AS document_request_id,
                dr.document_type,
                dr.details,
                dr.created_at AS request_created_at
            FROM secure_documents sd
            JOIN document_requests dr
              ON sd.related_table = 'document_requests'
             AND sd.related_record_id = dr.id
            WHERE lower(dr.employee_name) = lower(?)
              AND lower(dr.document_type) LIKE 'fiche de paie%'
              AND dr.status = 'sent'
            ORDER BY dr.created_at DESC, sd.created_at DESC, sd.id DESC
            """,
            (employee_name,),
        ).fetchall()

    if not rows:
        return None

    query_tokens = _extract_payslip_query_tokens(query_text)
    if not query_tokens:
        return dict(rows[0])

    best_row = None
    best_score = -1
    for row in rows:
        haystack = normalize_text(
            f"{row['document_type']} {row['details'] or ''} {row['file_name'] or ''}"
        )
        score = sum(1 for token in query_tokens if token in haystack)
        if score > best_score:
            best_score = score
            best_row = row

    return dict(best_row or rows[0])
