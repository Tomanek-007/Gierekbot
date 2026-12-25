from __future__ import annotations

import html
import os
import re

import httpx


def _setting(name: str) -> str:
    value = os.getenv(name, "").strip()
    if value:
        return value
    try:
        import keyring
        return (keyring.get_password("GIEREKBOT", name) or "").strip()
    except Exception:
        return ""

_E164 = re.compile(r"^\+[1-9]\d{7,14}$")
_API = "https://api.twilio.com/2010-04-01"


def remote_reminders_enabled() -> bool:
    return os.getenv("GIEREKBOT_REMOTE_REMINDERS", "").strip() == "1"


def _settings() -> tuple[str, str, str, str, str]:
    account = _setting("GIEREKBOT_TWILIO_ACCOUNT_SID")
    key = _setting("GIEREKBOT_TWILIO_API_KEY")
    secret = _setting("GIEREKBOT_TWILIO_API_SECRET")
    sender = _setting("GIEREKBOT_TWILIO_FROM")
    recipient = _setting("GIEREKBOT_PHONE_TO")
    if not all((account, key, secret, sender, recipient)):
        raise RuntimeError(
            "Brak konfiguracji Twilio. Ustaw lokalnie zmienne GIEREKBOT_TWILIO_* oraz GIEREKBOT_PHONE_TO."
        )
    if not account.startswith("AC") or not key.startswith("SK"):
        raise RuntimeError("Nieprawidłowy format Account SID lub API Key SID.")
    if not _E164.fullmatch(sender) or not _E164.fullmatch(recipient):
        raise RuntimeError("Numery Twilio muszą być zapisane w formacie międzynarodowym E.164.")
    return account, key, secret, sender, recipient


def _post(resource: str, data: dict[str, str]) -> str:
    account, key, secret, _, _ = _settings()
    url = f"{_API}/Accounts/{account}/{resource}.json"
    try:
        response = httpx.post(
            url, data=data, auth=(key, secret), timeout=httpx.Timeout(20.0, connect=8.0)
        )
        response.raise_for_status()
        payload = response.json()
    except httpx.HTTPStatusError as exc:
        # Do not expose response bodies: they may contain provider/account details.
        raise RuntimeError(f"Twilio odrzuciło żądanie (HTTP {exc.response.status_code}).") from None
    except (httpx.HTTPError, ValueError):
        raise RuntimeError("Nie udało się bezpiecznie połączyć z usługą Twilio.") from None
    sid = payload.get("sid")
    if not isinstance(sid, str) or not sid:
        raise RuntimeError("Twilio nie zwróciło identyfikatora operacji.")
    return sid


def send_sms(message: str) -> str:
    text = " ".join(str(message).split())
    if not text or len(text) > 1500:
        raise ValueError("Treść SMS musi mieć od 1 do 1500 znaków.")
    _, _, _, sender, recipient = _settings()
    return _post("Messages", {"To": recipient, "From": sender, "Body": text})


def place_call(message: str) -> str:
    text = " ".join(str(message).split())
    if not text or len(text) > 1000:
        raise ValueError("Treść połączenia musi mieć od 1 do 1000 znaków.")
    _, _, _, sender, recipient = _settings()
    twiml = (
        '<Response><Say language="pl-PL" voice="Polly.Jan">'
        + html.escape(text, quote=False)
        + "</Say></Response>"
    )
    return _post("Calls", {"To": recipient, "From": sender, "Twiml": twiml})
