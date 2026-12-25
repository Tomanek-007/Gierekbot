from __future__ import annotations

import os
import re
from urllib.parse import urlparse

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


def _config() -> tuple[str, str, str]:
    server = _setting("GIEREKBOT_NTFY_SERVER").rstrip("/")
    topic = _setting("GIEREKBOT_NTFY_TOPIC")
    token = _setting("GIEREKBOT_NTFY_TOKEN")
    if not server or not topic or not token:
        raise RuntimeError("Brak konfiguracji prywatnego serwera ntfy. Uruchom python -m gierekbot.telephony_setup.")
    parsed = urlparse(server)
    if parsed.scheme != "https" and parsed.hostname not in {"localhost", "127.0.0.1"}:
        raise RuntimeError("Serwer ntfy musi używać HTTPS.")
    if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.query or parsed.fragment:
        raise RuntimeError("Nieprawidłowy adres serwera ntfy.")
    if not re.fullmatch(r"[A-Za-z0-9_-]{16,128}", topic):
        raise RuntimeError("Temat ntfy musi mieć 16–128 znaków: litery, cyfry, podkreślenia lub myślniki.")
    return server, topic, token


def push_enabled() -> bool:
    try:
        _config()
        return True
    except RuntimeError:
        return False


def send_push(title: str, message: str) -> str:
    server, topic, token = _config()
    title = " ".join(str(title).split())[:100]
    message = " ".join(str(message).split())
    if not title or not message or len(message) > 2000:
        raise ValueError("Tytuł i treść powiadomienia są wymagane; treść może mieć maksymalnie 2000 znaków.")
    try:
        response = httpx.post(
            f"{server}/{topic}",
            content=message.encode("utf-8"),
            headers={
                "Authorization": f"Bearer {token}",
                "Title": title,
                "Priority": "default",
                "Tags": "robot",
            },
            timeout=httpx.Timeout(15.0, connect=5.0),
            follow_redirects=False,
        )
        response.raise_for_status()
        payload = response.json()
    except httpx.HTTPStatusError as exc:
        raise RuntimeError(f"Serwer ntfy odrzucił powiadomienie (HTTP {exc.response.status_code}).") from None
    except (httpx.HTTPError, ValueError):
        raise RuntimeError("Nie udało się połączyć z prywatnym serwerem ntfy.") from None
    event_id = payload.get("id")
    return event_id if isinstance(event_id, str) else "przyjęto"
