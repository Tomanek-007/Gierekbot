from __future__ import annotations

import getpass
import re
import sys
from urllib.parse import urlparse

import keyring

_SERVICE = "GIEREKBOT"
_PHONE = re.compile(r"^\+[1-9]\d{7,14}$")
_TOPIC = re.compile(r"^[A-Za-z0-9_-]{16,128}$")


def main() -> int:
    if sys.platform != "win32":
        print("Konfigurator zapisuje dane w Magazynie poświadczeń Windows 11.")
        return 2
    print("GIEREKBOT — konfiguracja prywatnych powiadomień ntfy.")
    print("Wartości zostaną zapisane w Magazynie poświadczeń Windows, nie w plikach projektu.")
    print("Najpierw skonfiguruj własny serwer ntfy z HTTPS i włączone uwierzytelnianie.\n")
    values = {
        "GIEREKBOT_NTFY_SERVER": input("Adres serwera ntfy (https://...): ").strip().rstrip("/"),
        "GIEREKBOT_NTFY_TOPIC": input("Losowy tajny temat (16–128 znaków): ").strip(),
        "GIEREKBOT_NTFY_TOKEN": getpass.getpass("Token dostępu ntfy: ").strip(),
    }
    parsed = urlparse(values["GIEREKBOT_NTFY_SERVER"])
    if parsed.scheme != "https" or not parsed.netloc or parsed.query or parsed.fragment:
        print("Serwer musi mieć prawidłowy adres HTTPS.")
        return 2
    if not _TOPIC.fullmatch(values["GIEREKBOT_NTFY_TOPIC"]):
        print("Temat musi mieć 16–128 znaków: litery, cyfry, _ lub -.")
        return 2
    if not values["GIEREKBOT_NTFY_TOKEN"]:
        print("Token nie może być pusty.")
        return 2
    try:
        for name, value in values.items():
            keyring.set_password(_SERVICE, name, value)
    except Exception as exc:
        print(f"Nie udało się zapisać ustawień w Windows Credential Manager: {type(exc).__name__}.")
        return 1
    print("\nZapisano konfigurację ntfy w Magazynie poświadczeń Windows.")
    print("Na telefonie zainstaluj ntfy (zalecana wersja F-Droid na Androidzie), dodaj własny serwer i zasubskrybuj dokładnie ten sam temat.")
    print("Aby włączyć również SMS/połączenia, skonfiguruj osobno Twilio.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
