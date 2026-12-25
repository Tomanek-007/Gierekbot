from __future__ import annotations

import re
from datetime import datetime, timedelta

_REL = re.compile(
    r"^przypomnij mi (.+?) za (\d+)\s*(sekund(?:ę|y)?|minut(?:ę|y)?|godzin(?:ę|y)?|dni|dzień)$",
    re.IGNORECASE,
)
_TOMORROW = re.compile(r"^przypomnij mi (.+?) jutro o (\d{1,2}):(\d{2})$", re.IGNORECASE)


def parse_reminder(text: str):
    value = text.strip().rstrip(".!?")
    now = datetime.now().astimezone()
    match = _REL.match(value)
    if match:
        title, count, unit = match.groups()
        amount, unit = int(count), unit.casefold()
        delta = (timedelta(seconds=amount) if unit.startswith("sekund")
                 else timedelta(minutes=amount) if unit.startswith("minut")
                 else timedelta(hours=amount) if unit.startswith("godzin")
                 else timedelta(days=amount))
        return title.strip(), now + delta
    match = _TOMORROW.match(value)
    if match:
        title, hour, minute = match.groups()
        hour, minute = int(hour), int(minute)
        if hour > 23 or minute > 59:
            return None
        day = (now + timedelta(days=1)).date()
        return title.strip(), now.replace(
            year=day.year, month=day.month, day=day.day,
            hour=hour, minute=minute, second=0, microsecond=0,
        )
    return None


def local_command(text: str):
    value = text.strip()
    lowered = value.casefold()
    if lowered.startswith(("zapamiętaj że ", "zapamietaj ze ")):
        fact = value.split(" ", 2)[2].strip()
        if fact:
            return "fact", fact
    for prefix in ("dodaj zadanie ", "dodaj zadanie: ", "zapisz zadanie "):
        if lowered.startswith(prefix):
            task = value[len(prefix):].strip()
            if task:
                return "task", task
    match = re.match(r"^(?:otwórz|otworz) (notatnik|kalkulator|eksplorator)$", lowered)
    if match:
        return "app", match.group(1)
    match = re.match(r"^(?:zakończ|zakoncz|oznacz) zadanie (\d+)(?: jako wykonane)?$", lowered)
    if match:
        return "complete_task", match.group(1)
    match = re.match(r"^(?:wyślij powiadomienie|wyslij powiadomienie)[: ]+(.+)$", value, re.IGNORECASE)
    if match:
        return "push", match.group(1).strip()
    match = re.match(r"^(?:wyślij sms|wyslij sms)[: ]+(.+)$", value, re.IGNORECASE)
    if match:
        return "sms", match.group(1).strip()
    match = re.match(r"^(?:zadzwoń do mnie i powiedz|zadzwon do mnie i powiedz)[: ]+(.+)$", value, re.IGNORECASE)
    if match:
        return "call", match.group(1).strip()
    reminder = parse_reminder(value)
    if reminder:
        return "reminder", reminder[0] + "|" + reminder[1].isoformat()
    return None
