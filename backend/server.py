from __future__ import annotations

import json
import os
import re
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib import parse

from discord_bot import send_status_notification, start_discord_bot_in_background
from hrflow_bot import SUPPORTED_INTENTS, parse_message
from hrflow_db import (
    bootstrap_admin_data,
    get_secure_document,
    initialize_database,
    load_company_settings,
    load_employees,
    update_accident_status,
    update_absence_status,
    update_appointment_status,
    update_company_settings,
    update_complaint_status,
    update_document_status,
    update_leave_status,
    update_telework_status,
)


ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent


def load_env_file() -> None:
    for env_path in (PROJECT_ROOT / ".env", ROOT / ".env"):
        if not env_path.exists():
            continue

        for line in env_path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#") or "=" not in stripped:
                continue
            key, value = stripped.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip())


class HRflowHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self) -> None:
        if self.path.startswith("/api/") or self.path.startswith("/health"):
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        super().end_headers()

    def do_OPTIONS(self) -> None:
        self.send_response(HTTPStatus.NO_CONTENT)
        self.end_headers()

    def do_GET(self) -> None:
        parsed_path = parse.urlparse(self.path)

        if parsed_path.path == "/health":
            self.write_json(HTTPStatus.OK, {"status": "ok", "service": "hrflow-server"})
            return

        if parsed_path.path == "/api/admin/bootstrap":
            self.write_json(HTTPStatus.OK, bootstrap_admin_data())
            return

        secure_document_match = re.fullmatch(r"/api/admin/secure-documents/(\d+)/download", parsed_path.path)
        if secure_document_match:
            self.handle_secure_document_download(int(secure_document_match.group(1)))
            return

        if parsed_path.path == "/api/intents":
            self.write_json(HTTPStatus.OK, {"intents": SUPPORTED_INTENTS})
            return

        super().do_GET()

    def do_POST(self) -> None:
        parsed_path = parse.urlparse(self.path)

        if parsed_path.path == "/api/ask":
            self.handle_chat_preview()
            return

        leave_match = re.fullmatch(r"/api/admin/conges/(\d+)/status", parsed_path.path)
        if leave_match:
            self.handle_status_update(leave_match.group(1), update_leave_status)
            return

        absence_match = re.fullmatch(r"/api/admin/absences/(\d+)/status", parsed_path.path)
        if absence_match:
            self.handle_status_update(absence_match.group(1), update_absence_status)
            return

        accident_match = re.fullmatch(r"/api/admin/accidents/(\d+)/status", parsed_path.path)
        if accident_match:
            self.handle_status_update(accident_match.group(1), update_accident_status)
            return

        document_match = re.fullmatch(r"/api/admin/documents/(\d+)/status", parsed_path.path)
        if document_match:
            self.handle_status_update(document_match.group(1), update_document_status)
            return

        telework_match = re.fullmatch(r"/api/admin/teletravail/(\d+)/status", parsed_path.path)
        if telework_match:
            self.handle_status_update(telework_match.group(1), update_telework_status)
            return

        appointment_match = re.fullmatch(r"/api/admin/appointments/(\d+)/status", parsed_path.path)
        if appointment_match:
            self.handle_status_update(appointment_match.group(1), update_appointment_status)
            return

        complaint_match = re.fullmatch(r"/api/admin/plaintes/(\d+)/status", parsed_path.path)
        if complaint_match:
            self.handle_status_update(complaint_match.group(1), update_complaint_status)
            return

        if parsed_path.path == "/api/admin/settings":
            self.handle_settings_update()
            return

        self.write_json(HTTPStatus.NOT_FOUND, {"error": "Route not found"})

    def handle_status_update(self, record_id: str, update_function) -> None:
        payload = self.read_json_body()
        status = payload.get("status", "").strip()
        if not status:
            self.write_json(HTTPStatus.BAD_REQUEST, {"error": "Missing status"})
            return

        notification = update_function(int(record_id), status)
        notified = False
        if notification:
            notified = send_status_notification(
                notification.get("discord_user_id", ""),
                notification.get("message", ""),
            )

        self.write_json(HTTPStatus.OK, {"ok": True, "status": status, "notified": notified})

    def handle_chat_preview(self) -> None:
        payload = self.read_json_body()
        question = payload.get("question", "").strip()
        sender_id = payload.get("sender_id", "preview-user")
        source = payload.get("source", "preview").strip() or "preview"
        sender_metadata = payload.get("sender_metadata")
        attachments = payload.get("attachments") or []
        if not question:
            self.write_json(HTTPStatus.BAD_REQUEST, {"error": "Missing question"})
            return

        employees = load_employees()
        parsed = parse_message(
            question,
            sender_id,
            employees,
            source=source,
            sender_metadata=sender_metadata,
            company_settings=load_company_settings(),
            attachment_count=len(attachments),
        )
        self.write_json(
            HTTPStatus.OK,
            {
                "intent": parsed.intent,
                "employee_name": parsed.employee_name,
                "reply_text": parsed.confirmation_text,
                "final_reply_text": parsed.final_reply_text,
                "summary_text": parsed.summary_text,
                "requires_confirmation": parsed.requires_confirmation,
                "interpreted_data": parsed.interpreted_data,
            },
        )

    def handle_settings_update(self) -> None:
        payload = self.read_json_body()
        settings = update_company_settings(payload)
        self.write_json(HTTPStatus.OK, {"ok": True, "settings": settings})

    def handle_secure_document_download(self, record_id: int) -> None:
        document = get_secure_document(record_id)
        if not document:
            self.write_json(HTTPStatus.NOT_FOUND, {"error": "Document not found"})
            return

        file_name = document["file_name"] or f"document-{record_id}.bin"
        body = document["content"] or b""
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", document["content_type"] or "application/octet-stream")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Content-Disposition", f'attachment; filename="{file_name}"')
        self.end_headers()
        self.wfile.write(body)

    def read_json_body(self) -> dict:
        content_length = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(content_length) if content_length else b"{}"
        if not raw_body:
            return {}
        return json.loads(raw_body.decode("utf-8"))

    def write_json(self, status: HTTPStatus, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=True).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    load_env_file()
    initialize_database()
    start_discord_bot_in_background()
    port = int(os.getenv("PORT", "8000"))
    server = ThreadingHTTPServer(("0.0.0.0", port), HRflowHandler)
    print(f"HRflow server running on http://127.0.0.1:{port}")
    print("API bootstrap: /api/admin/bootstrap")
    print("Discord bot: configure DISCORD_BOT_TOKEN to enable it")
    server.serve_forever()


if __name__ == "__main__":
    main()
