from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from datetime import date, datetime


SUPPORTED_INTENTS = {
    "leave_request": "demande de conge ou conge parental",
    "telework_request": "demande de teletravail",
    "absence_report": "signalement d'absence ou de retard",
    "accident_report": "alerte accident du travail",
    "document_request": "demande de document RH ou prise en charge Pass Navigo",
    "appointment_request": "demande de rendez-vous RH",
    "complaint": "plainte ou signalement confidentiel",
    "unknown": "message general",
}

DEFAULT_COMPANY_SETTINGS = {
    "telework_max_days_per_week": 2,
    "pass_navigo_enabled": True,
    "pass_navigo_coverage_percent": 50,
}

WEEKDAYS = ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche")

MONTH_LOOKUP = {
    "janvier": 1,
    "janv": 1,
    "fevrier": 2,
    "fevr": 2,
    "fev": 2,
    "mars": 3,
    "avril": 4,
    "avr": 4,
    "mai": 5,
    "juin": 6,
    "juillet": 7,
    "juil": 7,
    "aout": 8,
    "septembre": 9,
    "sept": 9,
    "octobre": 10,
    "oct": 10,
    "novembre": 11,
    "nov": 11,
    "decembre": 12,
    "dec": 12,
}

MONTH_PATTERN = (
    r"janvier|janv|fevrier|fevr|fev|mars|avril|avr|mai|juin|juillet|juil|"
    r"aout|septembre|sept|octobre|oct|novembre|nov|decembre|dec"
)


@dataclass
class ParsedMessage:
    intent: str
    employee_name: str
    sender_id: str
    source: str
    confirmation_text: str
    final_reply_text: str
    summary_text: str
    interpreted_data: dict
    requires_confirmation: bool = True


def normalize_text(text: str) -> str:
    normalized = unicodedata.normalize("NFD", text or "")
    normalized = "".join(char for char in normalized if unicodedata.category(char) != "Mn")
    return re.sub(r"\s+", " ", normalized.lower()).strip()


def now_iso() -> str:
    return datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


def display_date(now: datetime | None = None) -> str:
    current = now or datetime.now()
    months = [
        "janv.",
        "fevr.",
        "mars",
        "avr.",
        "mai",
        "juin",
        "juil.",
        "aout",
        "sept.",
        "oct.",
        "nov.",
        "dec.",
    ]
    return f"{current.day:02d} {months[current.month - 1]}"


def display_time(now: datetime | None = None) -> str:
    current = now or datetime.now()
    return current.strftime("%Hh%M")


def display_timestamp(now: datetime | None = None) -> str:
    current = now or datetime.now()
    return f"{display_date(current)} {current.strftime('%H:%M')}"


def _matches_employee_name(message_text: str, employee_name: str) -> bool:
    normalized_message = normalize_text(message_text)
    normalized_name = normalize_text(employee_name)
    return bool(normalized_name and normalized_name in normalized_message)


def match_employee(sender_id: str, employees: list[dict], sender_metadata: dict | None = None, message_text: str = "") -> dict | None:
    sender_metadata = sender_metadata or {}
    digits = re.sub(r"\D", "", sender_id or "")
    normalized_sender_id = str(sender_id or "").strip().lower()
    candidate_names = [
        normalize_text(sender_metadata.get("username", "")),
        normalize_text(sender_metadata.get("global_name", "")),
        normalize_text(sender_metadata.get("display_name", "")),
    ]
    candidate_names = [candidate for candidate in candidate_names if candidate]

    for employee in employees:
        employee_phone = re.sub(r"\D", "", employee.get("phone", "") or "")
        employee_discord_id = str(employee.get("discord_user_id", "") or "").strip().lower()
        employee_discord_username = normalize_text(employee.get("discord_username", ""))
        employee_name = normalize_text(employee.get("name", ""))

        if digits and employee_phone and digits == employee_phone:
            return employee
        if normalized_sender_id and employee_discord_id and normalized_sender_id == employee_discord_id:
            return employee
        if employee_discord_username and employee_discord_username in candidate_names:
            return employee
        if employee_name and employee_name in candidate_names:
            return employee
        if message_text and _matches_employee_name(message_text, employee.get("name", "")):
            return employee

    return None


def extract_duration_days(text: str) -> int | None:
    match = re.search(r"(\d+)\s*(jour|jours|day|days)", normalize_text(text))
    return int(match.group(1)) if match else None


def _token_has_year(token: str) -> bool:
    normalized = normalize_text(token)
    numeric_match = re.fullmatch(r"\d{1,2}[/-]\d{1,2}[/-](\d{2,4})", normalized)
    if numeric_match:
        return True
    text_match = re.fullmatch(rf"\d{{1,2}}\s*(?:{MONTH_PATTERN})\.?\s+(\d{{4}})", normalized)
    return bool(text_match)


def _coerce_year(year_token: str | None, fallback_year: int | None = None) -> int:
    if year_token:
        year = int(year_token)
        return year + 2000 if year < 100 else year
    return fallback_year or datetime.now().year


def parse_date_token(token: str, fallback_year: int | None = None) -> date | None:
    normalized = normalize_text(token)

    numeric_match = re.fullmatch(r"(\d{1,2})[/-](\d{1,2})(?:[/-](\d{2,4}))?", normalized)
    if numeric_match:
        day = int(numeric_match.group(1))
        month = int(numeric_match.group(2))
        year = _coerce_year(numeric_match.group(3), fallback_year)
        try:
            return date(year, month, day)
        except ValueError:
            return None

    text_match = re.fullmatch(rf"(\d{{1,2}})\s*({MONTH_PATTERN})\.?(?:\s+(\d{{4}}))?", normalized)
    if not text_match:
        return None

    day = int(text_match.group(1))
    month = MONTH_LOOKUP.get(text_match.group(2).rstrip("."))
    year = _coerce_year(text_match.group(3), fallback_year)
    if not month:
        return None

    try:
        return date(year, month, day)
    except ValueError:
        return None


def extract_date_tokens(text: str) -> list[str]:
    normalized = normalize_text(text)

    range_match = re.search(
        rf"\bdu\s+(\d{{1,2}})\s+au\s+(\d{{1,2}})\s+({MONTH_PATTERN})(?:\s+(\d{{4}}))?\b",
        normalized,
    )
    if range_match:
        day_start, day_end, month_token, year_token = range_match.groups()
        if year_token:
            month_value = f"{month_token} {year_token}"
        else:
            month_value = month_token
        return [f"{int(day_start)} {month_value}", f"{int(day_end)} {month_value}"]

    patterns = re.findall(r"\b\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?\b", text)
    if patterns:
        return patterns[:2]

    compact_patterns = re.findall(
        rf"\b\d{{1,2}}\s*(?:{MONTH_PATTERN})\.?(?:\s+\d{{4}})?\b",
        normalized,
    )
    if compact_patterns:
        return compact_patterns[:2]

    return []


def extract_duration_from_dates(text: str) -> int | None:
    tokens = extract_date_tokens(text)
    if len(tokens) < 2:
        return None

    start = parse_date_token(tokens[0])
    if not start:
        return None

    end = parse_date_token(tokens[1], fallback_year=start.year)
    if not end:
        return None

    if end < start and not _token_has_year(tokens[1]):
        try:
            end = end.replace(year=end.year + 1)
        except ValueError:
            return None

    if end < start:
        return None

    return (end - start).days + 1


def extract_weekday_tokens(text: str) -> list[str]:
    normalized = normalize_text(text)
    return [day for day in WEEKDAYS if re.search(rf"\b{day}\b", normalized)]


def extract_time_token(text: str) -> str:
    match = re.search(r"\b(\d{1,2})(?:[:h](\d{2}))?\b", text)
    if not match:
        return "A confirmer"
    hours = int(match.group(1))
    minutes = match.group(2) or "00"
    return f"{hours:02d}h{minutes}"


def extract_reason(text: str) -> str:
    normalized = text.strip()
    if len(normalized) <= 80:
        return normalized
    return normalized[:77].rstrip() + "..."


def extract_requested_days(text: str) -> int:
    explicit_days = extract_duration_days(text)
    if explicit_days is not None:
        return explicit_days

    duration_from_dates = extract_duration_from_dates(text)
    if duration_from_dates is not None:
        return duration_from_dates

    weekday_tokens = extract_weekday_tokens(text)
    if weekday_tokens:
        return len(weekday_tokens)

    normalized = normalize_text(text)
    if "semaine complete" in normalized or "toute la semaine" in normalized:
        return 5

    return 1


def extract_requested_dates(text: str) -> str:
    tokens = extract_date_tokens(text)
    if tokens:
        if len(tokens) == 1:
            return tokens[0]
        return f"{tokens[0]} - {tokens[1]}"

    weekdays = extract_weekday_tokens(text)
    if weekdays:
        return ", ".join(day.capitalize() for day in weekdays)

    return "A confirmer"


def detect_leave_type(text: str) -> str:
    normalized = normalize_text(text)
    if any(keyword in normalized for keyword in ["parental", "paternite", "maternite", "adoption"]):
        return "parental"
    return "annual"


def detect_document_request(text: str) -> tuple[str, str, str]:
    normalized = normalize_text(text)
    if "pass navigo" in normalized or "navigo" in normalized or "remboursement transport" in normalized:
        return (
            "benefit",
            "Prise en charge Pass Navigo",
            "Remboursement abonnement transport",
        )
    if "fiche de paie" in normalized or "payslip" in normalized or "pay slip" in normalized:
        return ("document", "Fiche de paie", extract_reason(text))
    if "contrat" in normalized:
        return ("document", "Copie contrat de travail", extract_reason(text))
    if "attestation" in normalized:
        return ("document", "Attestation de travail", extract_reason(text))
    if "justificatif" in normalized:
        return ("document", "Depot de justificatif RH", extract_reason(text))
    return ("document", "Document RH", extract_reason(text))


def detect_accident_severity(text: str) -> str:
    normalized = normalize_text(text)
    if any(keyword in normalized for keyword in ["urgence", "hopital", "samu", "saignement", "fracture", "grave"]):
        return "high"
    if any(keyword in normalized for keyword in ["douleur", "blessure", "chute", "incident"]):
        return "medium"
    return "low"


def classify_intent(text: str) -> str:
    normalized = normalize_text(text)
    if any(keyword in normalized for keyword in ["accident du travail", "accident", "blessure au travail", "chute au travail"]):
        return "accident_report"
    if any(keyword in normalized for keyword in ["teletravail", "remote", "work from home", "wfh"]):
        return "telework_request"
    if any(keyword in normalized for keyword in ["conge", "vacation", "leave", "holiday", "maternite", "paternite", "parental"]):
        return "leave_request"
    if "poser" in normalized and (
        extract_duration_days(text) is not None
        or len(extract_date_tokens(text)) >= 1
        or any(keyword in normalized for keyword in ["vacances", "repos", "cp"])
    ):
        return "leave_request"
    if any(keyword in normalized for keyword in ["absence", "absent", "retard", "late", "malade", "sick"]):
        return "absence_report"
    if any(keyword in normalized for keyword in ["pass navigo", "navigo", "remboursement transport", "fiche de paie", "contrat", "attestation", "document", "payslip", "justificatif"]):
        return "document_request"
    if any(keyword in normalized for keyword in ["rendez", "rdv", "appointment", "meeting"]):
        return "appointment_request"
    if any(keyword in normalized for keyword in ["plainte", "harcelement", "harassment", "discrimination", "confidentiel", "confidentielle", "anonyme"]):
        return "complaint"
    return "unknown"


def build_leave_data(text: str, employee: dict | None, source: str, attachment_count: int) -> dict:
    tokens = extract_date_tokens(text)
    duration = extract_requested_days(text)
    leave_type = detect_leave_type(text)
    solde_initial = employee.get("solde", duration) if employee else duration
    remaining_balance = solde_initial if leave_type == "parental" else max(solde_initial - duration, 0)
    return {
        "employee_name": employee["name"] if employee else "Employe inconnu",
        "leave_type": leave_type,
        "debut": tokens[0] if tokens else "A confirmer",
        "fin": tokens[1] if len(tokens) > 1 else (tokens[0] if tokens else "A confirmer"),
        "duree": duration,
        "solde": remaining_balance,
        "status": "pending",
        "date": display_date(),
        "source": source,
        "policy_note": "Circuit specifique conge parental." if leave_type == "parental" else "",
        "secure_document_count": attachment_count,
        "raw_message": text,
    }


def build_telework_data(text: str, employee: dict | None, source: str, company_settings: dict) -> dict:
    requested_days = extract_requested_days(text)
    policy_max = int(company_settings.get("telework_max_days_per_week", DEFAULT_COMPANY_SETTINGS["telework_max_days_per_week"]))
    return {
        "employee_name": employee["name"] if employee else "Employe inconnu",
        "requested_days": requested_days,
        "requested_dates": extract_requested_dates(text),
        "policy_max_days": policy_max,
        "policy_compliant": requested_days <= policy_max,
        "status": "pending",
        "date": display_date(),
        "source": source,
        "policy_note": f"Politique actuelle : {policy_max} jour(s) max par semaine.",
        "raw_message": text,
    }


def build_absence_data(text: str, employee: dict | None, source: str, attachment_count: int) -> dict:
    normalized = normalize_text(text)
    absence_type = "Retard" if "retard" in normalized or "late" in normalized else "Absence"
    return {
        "employee_name": employee["name"] if employee else "Employe inconnu",
        "date": display_date(),
        "type": absence_type,
        "motif": extract_reason(text),
        "justificatif": attachment_count > 0,
        "secure_document_count": attachment_count,
        "status": "pending",
        "source": source,
        "raw_message": text,
    }


def build_accident_data(text: str, employee: dict | None, source: str, attachment_count: int) -> dict:
    return {
        "employee_name": employee["name"] if employee else "Employe inconnu",
        "date": display_date(),
        "heure": display_time(),
        "description": extract_reason(text),
        "severity": detect_accident_severity(text),
        "justificatif": attachment_count > 0,
        "secure_document_count": attachment_count,
        "status": "new",
        "source": source,
        "raw_message": text,
    }


def build_document_data(text: str, employee: dict | None, source: str, company_settings: dict, attachment_count: int) -> dict:
    request_category, document_type, details = detect_document_request(text)
    navigo_enabled = bool(company_settings.get("pass_navigo_enabled", DEFAULT_COMPANY_SETTINGS["pass_navigo_enabled"]))
    coverage_percent = int(
        company_settings.get(
            "pass_navigo_coverage_percent",
            DEFAULT_COMPANY_SETTINGS["pass_navigo_coverage_percent"],
        )
    )

    policy_note = ""
    if document_type == "Prise en charge Pass Navigo":
        if navigo_enabled:
            policy_note = f"Prise en charge active a {coverage_percent}%."
        else:
            policy_note = "Prise en charge Pass Navigo actuellement desactivee."

    return {
        "employee_name": employee["name"] if employee else "Employe inconnu",
        "document_type": document_type,
        "request_category": request_category,
        "details": details,
        "date": display_date(),
        "status": "new",
        "source": source,
        "policy_note": policy_note,
        "secure_document_count": attachment_count,
        "raw_message": text,
    }


def build_appointment_data(text: str, employee: dict | None, source: str) -> dict:
    tokens = extract_date_tokens(text)
    return {
        "employee_name": employee["name"] if employee else "Employe inconnu",
        "date": tokens[0] if tokens else display_date(),
        "heure": extract_time_token(text),
        "motif": extract_reason(text),
        "status": "pending",
        "source": source,
        "raw_message": text,
    }


def build_complaint_data(text: str, sender_id: str, source: str) -> dict:
    normalized = normalize_text(text)
    return {
        "date": display_date(),
        "heure": display_time(),
        "message": text.strip(),
        "status": "new",
        "source": source,
        "sender_id": sender_id,
        "raw_message": text,
        "is_anonymous": "anonyme" in normalized or "anonymous" in normalized,
    }


def document_fragment(attachment_count: int) -> str:
    if attachment_count <= 0:
        return ""
    if attachment_count == 1:
        return "1 document securise sera joint."
    return f"{attachment_count} documents securises seront joints."


def build_confirmation_text(summary_text: str, details: list[str]) -> str:
    extra = " ".join(detail for detail in details if detail).strip()
    if extra:
        return f"J'ai compris : {summary_text}. {extra} Repondez OUI pour transmettre ou NON pour annuler."
    return f"J'ai compris : {summary_text}. Repondez OUI pour transmettre ou NON pour annuler."


def parse_message(
    message_text: str,
    sender_id: str,
    employees: list[dict],
    source: str = "discord",
    sender_metadata: dict | None = None,
    company_settings: dict | None = None,
    attachment_count: int = 0,
) -> ParsedMessage:
    settings = {**DEFAULT_COMPANY_SETTINGS, **(company_settings or {})}
    employee = match_employee(sender_id, employees, sender_metadata, message_text)
    employee_name = employee["name"] if employee else "Employe inconnu"
    intent = classify_intent(message_text)

    if intent == "leave_request":
        interpreted_data = build_leave_data(message_text, employee, source, attachment_count)
        if interpreted_data["leave_type"] == "parental":
            summary_text = (
                f"une declaration de conge parental pour {employee_name} du "
                f"{interpreted_data['debut']} au {interpreted_data['fin']}"
            )
            final_reply_text = (
                f"Bonjour {employee_name}, votre declaration de conge parental a bien ete transmise a l'equipe RH."
            )
        else:
            summary_text = (
                f"une demande de conge pour {employee_name} du {interpreted_data['debut']} au "
                f"{interpreted_data['fin']} ({interpreted_data['duree']} jour(s))"
            )
            final_reply_text = f"Bonjour {employee_name}, votre demande de conge a bien ete transmise a l'equipe RH."
        confirmation_text = build_confirmation_text(
            summary_text,
            [interpreted_data["policy_note"], document_fragment(attachment_count)],
        )
    elif intent == "telework_request":
        interpreted_data = build_telework_data(message_text, employee, source, settings)
        summary_text = (
            f"une demande de teletravail de {interpreted_data['requested_days']} jour(s) pour "
            f"{employee_name} ({interpreted_data['requested_dates']})"
        )
        policy_note = interpreted_data["policy_note"]
        if not interpreted_data["policy_compliant"]:
            policy_note += " Cette demande depasse la limite et sera marquee pour revue RH."
        confirmation_text = build_confirmation_text(summary_text, [policy_note])
        final_reply_text = (
            f"Bonjour {employee_name}, votre demande de teletravail a ete transmise. {policy_note}"
        )
    elif intent == "absence_report":
        interpreted_data = build_absence_data(message_text, employee, source, attachment_count)
        summary_text = f"un signalement de {interpreted_data['type'].lower()} pour {employee_name}"
        confirmation_text = build_confirmation_text(summary_text, [document_fragment(attachment_count)])
        final_reply_text = (
            f"Bonjour {employee_name}, votre signalement de {interpreted_data['type'].lower()} a bien ete transmis a l'equipe RH."
        )
    elif intent == "accident_report":
        interpreted_data = build_accident_data(message_text, employee, source, attachment_count)
        summary_text = f"une alerte accident du travail pour {employee_name}"
        severity_note = {
            "high": "Niveau d'urgence eleve detecte.",
            "medium": "Incident a suivre rapidement.",
            "low": "Signalement transmis pour verification.",
        }[interpreted_data["severity"]]
        confirmation_text = build_confirmation_text(
            summary_text,
            [severity_note, document_fragment(attachment_count)],
        )
        final_reply_text = (
            f"Bonjour {employee_name}, votre alerte accident du travail a ete transmise a l'equipe RH. {severity_note}"
        )
    elif intent == "document_request":
        interpreted_data = build_document_data(message_text, employee, source, settings, attachment_count)
        if interpreted_data["document_type"] == "Prise en charge Pass Navigo":
            policy_note = interpreted_data["policy_note"]
            summary_text = f"une demande de prise en charge Pass Navigo pour {employee_name}"
            final_reply_text = (
                f"Bonjour {employee_name}, votre demande de prise en charge Pass Navigo a bien ete transmise a l'equipe RH. {policy_note}"
            )
        else:
            summary_text = f"une demande de document RH ({interpreted_data['document_type']}) pour {employee_name}"
            final_reply_text = (
                f"Bonjour {employee_name}, votre demande de document RH a bien ete transmise a l'equipe RH."
            )
        confirmation_text = build_confirmation_text(
            summary_text,
            [interpreted_data["policy_note"], document_fragment(attachment_count)],
        )
    elif intent == "appointment_request":
        interpreted_data = build_appointment_data(message_text, employee, source)
        summary_text = (
            f"une demande de rendez-vous RH pour {employee_name} le {interpreted_data['date']} a {interpreted_data['heure']}"
        )
        confirmation_text = build_confirmation_text(summary_text, [])
        final_reply_text = (
            f"Bonjour {employee_name}, votre demande de rendez-vous RH a bien ete transmise a l'equipe RH."
        )
    elif intent == "complaint":
        interpreted_data = build_complaint_data(message_text, sender_id, source)
        summary_text = "un signalement confidentiel"
        confirmation_text = build_confirmation_text(
            summary_text,
            ["Le ticket restera visible uniquement dans l'espace de traitement RH."],
        )
        final_reply_text = (
            "Votre signalement confidentiel a bien ete transmis dans HRflow pour traitement securise."
        )
    else:
        interpreted_data = {"raw_message": message_text, "source": source}
        summary_text = "message non reconnu"
        confirmation_text = (
            "Je peux vous aider pour un conge, un conge parental, une demande de teletravail, "
            "une absence, un accident du travail, un document RH, une prise en charge Pass Navigo, "
            "un rendez-vous RH ou une plainte."
        )
        return ParsedMessage(
            intent=intent,
            employee_name=employee_name,
            sender_id=sender_id,
            source=source,
            confirmation_text=confirmation_text,
            final_reply_text=confirmation_text,
            summary_text=summary_text,
            interpreted_data=interpreted_data,
            requires_confirmation=False,
        )

    return ParsedMessage(
        intent=intent,
        employee_name=employee_name,
        sender_id=sender_id,
        source=source,
        confirmation_text=confirmation_text,
        final_reply_text=final_reply_text,
        summary_text=summary_text,
        interpreted_data=interpreted_data,
        requires_confirmation=True,
    )
