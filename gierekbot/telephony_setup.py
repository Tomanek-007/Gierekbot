from __future__ import annotations

import getpass
import re
import sys

import keyring

_SERVICE = "GIEREKBOT"
_PHONE = re.compile(r"^\+[1-9]\d{7,14}$")


def main() -> int:
    if sys.platform != "win32":
        print("Konfigurator zapisuje dane w Magazynie poświadczeń Windows 11.")
        return 2
    print("Konfiguracja Twilio — dane zostaną zapisane w Magazynie poświadczeń Windows.")
    print("Nie wpisuj tych danych do repozytorium ani do rozmowy z asystentem.\n")
    values = {
        "GIEREKBOT_TWILIO_ACCOUNT_SID": input("Twilio Account SID (AC...): ").strip(),
        "GIEREKBOT_TWILIO_API_KEY": input("Twilio API Key SID (SK...): ").strip(),
        "GIEREKBOT_TWILIO_API_SECRET": getpass.getpass("Twilio API Key Secret: ").strip(),
        "GIEREKBOT_TWILIO_FROM": input("Twilio numer nadawcy (+...): ").strip(),
        "GIEREKBOT_PHONE_TO": input("Twój numer docelowy (+...): ").strip(),
    }
    if not values["GIEREKBOT_TWILIO_ACCOUNT_SID"].startswith("AC"):
        print("Nieprawidłowy Account SID.")
        return 2
    if not values["GIEREKBOT_TWILIO_API_KEY"].startswith("SK"):
        print("Nieprawidłowy API Key SID.")
        return 2
    if not values["GIEREKBOT_TWILIO_API_SECRET"]:
        print("Sekret API nie może być pusty.")
        return 2
    for name in ("GIEREKBOT_TWILIO_FROM", "GIEREKBOT_PHONE_TO"):
        if not _PHONE.fullmatch(values[name]):
            print(f"Nieprawidłowy numer w polu {name}; wymagany format E.164, np. +48123456789.")
            return 2
    try:
        for name, value in values.items():
            keyring.set_password(_SERVICE, name, value)
    except Exception as exc:
        print(f"Nie udało się zapisać poświadczeń Windows: {type(exc).__name__}.")
        return 1
    print("\nZapisano dane w Magazynie poświadczeń Windows. Sekret API nie był wyświetlany.")
    print("Aby włączyć SMS przy przypomnieniach, ustaw GIEREKBOT_REMOTE_REMINDERS=1.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
