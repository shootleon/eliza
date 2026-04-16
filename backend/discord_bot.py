#__future__ permet de mieux gérer les annotations de types
#asyncio permet de programmer de façon asynchrone
#io permet de manipuler les flux mémoire (manipuler des bytes en fichiers de mémoire)
#os permet d'accéder aux fichier de l'oridnateur
#re importe les expression régulière
#threading permet de démarrer le bot en arrière plan de façon distincte

from __future__ import annotations

import asyncio
import io
import os
import re
import threading
#importer depuis le fichier de l'application la gestion de texte et la DB
from hrflow_bot import ParsedMessage, normalize_text, parse_message
from hrflow_db import (
    clear_pending_confirmation,
    create_hr_record,
    get_employee_by_discord_user,
    get_latest_available_payslip,
    get_pending_confirmation,
    link_discord_user,
    load_company_settings,
    load_employees,
    save_pending_confirmation,
    store_chat_message,
    update_document_status,
)


texte_par_défault = (
    "Je peux vous aider à preparer une demande de congé, un congé parental, une demande de teletravail, "
    "une absence, signaler accident de travail, une demande de document RH, une prise en charge de votre Pass Navigo, "
    "prendre un rendez-vous avec le service RH ou une plainte. Je vous demanderai toujours confirmation avant transmission. "
    "Pour lier votre compte Discord a un employe, envoyez "
    "`link Prenom Nom`."
)

#mot clef pour confirmer l'envoi de la demande

confirmer_wordlist = {
    "oui",
    "ok",
    "okay",
    "yes",
    "je confirme",
    "confirmer",
    "valider",
    "valide",
}

#mot pour annuler la demande

annuler_wordlist = {"non", "annuler", "annule", "cancel", "stop", "no"}

#stoque le client discord actif et la boucle asynchrone qui s'execute
DISCORD_CLIENT = None
DISCORD_LOOP = None

#permet de récupérer les channel autorisé

def parse_channel_ids(raw_value: str) -> set[int]:
    values = set()
    for chunk in (raw_value or "").split(","):
        cleaned = chunk.strip()
        if cleaned.isdigit():
            values.add(int(cleaned))
    return values


def start_discord_bot_in_background() -> None:
    token = os.getenv("DISCORD_BOT_TOKEN", "").strip()
    if not token:
        print("Discord bot disabled because DISCORD_BOT_TOKEN is missing.")
        return

    try:
        import discord  # noqa: F401
    except ImportError as exc:
        print(f"Discord bot disabled because discord.py is not installed: {exc}")
        return

    thread = threading.Thread(target=run_discord_bot, name="discord-bot", daemon=True)
    thread.start()


async def _send_direct_message(discord_user_id: str, message_text: str) -> bool:
    if DISCORD_CLIENT is None:
        return False

    try:
        user_id = int(str(discord_user_id).strip())
    except (TypeError, ValueError):
        return False

    user = DISCORD_CLIENT.get_user(user_id)
    if user is None:
        user = await DISCORD_CLIENT.fetch_user(user_id)
    if user is None:
        return False

    await user.send(message_text)
    return True


def send_status_notification(discord_user_id: str, message_text: str) -> bool:
    if not discord_user_id or not message_text or DISCORD_CLIENT is None or DISCORD_LOOP is None:
        return False

    future = asyncio.run_coroutine_threadsafe(
        _send_direct_message(discord_user_id, message_text),
        DISCORD_LOOP,
    )
    try:
        return bool(future.result(timeout=10))
    except Exception as exc:  # pragma: no cover - defensive logging for runtime integration
        print(f"Discord notification failed for {discord_user_id}: {exc}")
        return False


def run_discord_bot() -> None:
    import discord

    global DISCORD_CLIENT

    intents = discord.Intents.default()
    intents.guilds = True
    intents.messages = True
    intents.message_content = True

    client = discord.Client(intents=intents)
    DISCORD_CLIENT = client
    allowed_channel_ids = parse_channel_ids(os.getenv("DISCORD_ALLOWED_CHANNEL_IDS", ""))
    token = os.getenv("DISCORD_BOT_TOKEN", "").strip()

    def is_supported_channel(message) -> bool:
        if message.guild is None:
            return True
        return bool(allowed_channel_ids and message.channel.id in allowed_channel_ids)

    def sender_metadata(message) -> dict:
        return {
            "username": getattr(message.author, "name", ""),
            "global_name": getattr(message.author, "global_name", "") or "",
            "display_name": getattr(message.author, "display_name", "") or "",
        }

    def build_reply(parsed, text: str) -> str:
        if parsed.employee_name != "Employe inconnu":
            return text
        return (
            f"{text} Si c'est votre premier message sur Discord, envoyez "
            "`link Prenom Nom` pour lier votre compte."
        )

    def matches_choice(text: str, choices: set[str]) -> bool:
        simplified = re.sub(r"[.!?,;:]+$", "", text).strip()
        return simplified in choices or any(simplified.startswith(f"{choice} ") for choice in choices)

    def rebuild_parsed_message(pending: dict) -> ParsedMessage:
        return ParsedMessage(
            intent=pending["intent"],
            employee_name=pending["employee_name"],
            sender_id=pending["sender_id"],
            source=pending["source"],
            confirmation_text=pending["confirmation_text"],
            final_reply_text=pending["final_reply_text"],
            summary_text=pending["summary_text"],
            interpreted_data=pending["interpreted_data"],
            requires_confirmation=True,
        )

    async def collect_documents(message) -> list[dict]:
        documents = []
        for attachment in getattr(message, "attachments", []):
            content = await attachment.read(use_cached=True)
            documents.append(
                {
                    "file_name": attachment.filename,
                    "content_type": attachment.content_type or "application/octet-stream",
                    "size_bytes": attachment.size,
                    "content": content,
                }
            )
        return documents

    def is_payslip_request(parsed: ParsedMessage) -> bool:
        document_type = parsed.interpreted_data.get("document_type", "")
        return parsed.intent == "document_request" and normalize_text(document_type).startswith("fiche de paie")

    def is_verified_payslip_owner(parsed: ParsedMessage) -> bool:
        linked_employee = get_employee_by_discord_user(parsed.sender_id)
        if not linked_employee:
            return False
        return normalize_text(linked_employee.get("name", "")) == normalize_text(parsed.employee_name)

    async def send_available_payslip(message, parsed: ParsedMessage, created_record: dict | None = None) -> bool:
        if not is_payslip_request(parsed):
            return False
        if not is_verified_payslip_owner(parsed):
            return False

        payslip = get_latest_available_payslip(
            employee_name=parsed.employee_name,
            query_text=parsed.interpreted_data.get("raw_message", ""),
        )
        if not payslip:
            return False

        filename = payslip.get("file_name") or "fiche_de_paie.pdf"
        file_bytes = payslip.get("content") or b""
        if not file_bytes:
            return False

        if created_record and created_record.get("table") == "document_requests":
            update_document_status(created_record["id"], "sent")

        await message.author.send(
            content=(
                f"Bonjour {parsed.employee_name}, voici votre {payslip.get('document_type', 'fiche de paie')}."
            ),
            file=discord.File(io.BytesIO(file_bytes), filename=filename),
        )
        return True

    @client.event
    async def on_ready() -> None:
        global DISCORD_LOOP
        DISCORD_LOOP = asyncio.get_running_loop()
        print(f"Discord bot connected as {client.user}")
        if allowed_channel_ids:
            print(f"Discord bot allowed channels: {sorted(allowed_channel_ids)}")
        else:
            print("Discord bot listening to direct messages only.")

    @client.event
    async def on_message(message) -> None:
        if message.author.bot or not is_supported_channel(message):
            return

        content = (message.content or "").strip()
        if not content:
            await message.reply("Envoyez un message texte pour creer une demande RH.", mention_author=False)
            return

        normalized = normalize_text(content)
        if normalized in {"help", "!help", "/help"}:
            await message.reply(texte_par_défault, mention_author=False)
            return

        if normalized in {"whoami", "!whoami", "/whoami"}:
            employee = get_employee_by_discord_user(str(message.author.id))
            if employee:
                await message.reply(
                    f"Votre compte Discord est lie a {employee['name']} ({employee['department']}).",
                    mention_author=False,
                )
            else:
                await message.reply(
                    "Aucun employe n'est encore lie a votre compte. Utilisez `link Prenom Nom`.",
                    mention_author=False,
                )
            return

        link_match = re.match(r"^(?:!|/)?link\s+(.+)$", content, re.IGNORECASE)
        if link_match:
            employee_query = link_match.group(1).strip()
            linked_employee = link_discord_user(
                employee_query=employee_query,
                discord_user_id=str(message.author.id),
                discord_username=getattr(message.author, "name", ""),
            )
            if linked_employee:
                await message.reply(
                    f"Compte lie a {linked_employee['name']}. Vos prochains messages seront attribues a cet employe.",
                    mention_author=False,
                )
            else:
                await message.reply(
                    "Je n'ai pas trouve un employe unique avec ce nom. Essayez le nom complet, par exemple "
                    "`link Lucie Martin`.",
                    mention_author=False,
                )
            return

        pending = get_pending_confirmation(str(message.author.id), "discord")
        if pending and matches_choice(normalized, confirmer_wordlist):
            parsed = rebuild_parsed_message(pending)
            created_record = create_hr_record(parsed, documents=pending.get("documents", []))
            store_chat_message(parsed, parsed.interpreted_data.get("raw_message", content))
            clear_pending_confirmation(str(message.author.id), "discord")
            payslip_sent = await send_available_payslip(message, parsed, created_record)
            if payslip_sent:
                await message.reply(
                    build_reply(
                        parsed,
                        "Votre fiche de paie etait disponible. Je viens de vous l'envoyer en message prive securise.",
                    ),
                    mention_author=False,
                )
                return

            if is_payslip_request(parsed) and not is_verified_payslip_owner(parsed):
                await message.reply(
                    build_reply(
                        parsed,
                        (
                            f"{parsed.final_reply_text} Pour recevoir automatiquement une fiche de paie, "
                            "votre compte Discord doit d'abord etre lié avec `link Prenom Nom`."
                        ),
                    ),
                    mention_author=False,
                )
                return

            await message.reply(build_reply(parsed, parsed.final_reply_text), mention_author=False)
            return

        if pending and matches_choice(normalized, annuler_wordlist):
            clear_pending_confirmation(str(message.author.id), "discord")
            await message.reply(
                "Demande annulee. Reformulez votre besoin quand vous voulez et je vous redemanderai confirmation.",
                mention_author=False,
            )
            return

        parsed = parse_message(
            message_text=content,
            sender_id=str(message.author.id),
            employees=load_employees(),
            source="discord",
            sender_metadata=sender_metadata(message),
            company_settings=load_company_settings(),
            attachment_count=len(getattr(message, "attachments", [])),
        )

        if not parsed.requires_confirmation:
            store_chat_message(parsed, content)
            await message.reply(build_reply(parsed, parsed.confirmation_text), mention_author=False)
            return

        documents = await collect_documents(message)
        save_pending_confirmation(parsed, documents=documents)
        await message.reply(build_reply(parsed, parsed.confirmation_text), mention_author=False)

    client.run(token)
