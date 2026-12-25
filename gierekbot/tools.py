from __future__ import annotations

import os
import platform
import subprocess
from dataclasses import dataclass


@dataclass(frozen=True)
class ToolResult:
    ok: bool
    message: str


# Only fixed, named actions are exposed. No model-generated shell command.
APP_ALLOWLIST = {
    "notatnik": ["notepad.exe"],
    "kalkulator": ["calc.exe"],
    "eksplorator": ["explorer.exe"],
}


def open_app(name: str) -> ToolResult:
    if platform.system() != "Windows":
        return ToolResult(False, "Ta funkcja jest dostępna tylko w Windows.")
    key = name.strip().casefold()
    command = APP_ALLOWLIST.get(key)
    if not command:
        return ToolResult(False, "Aplikacja nie znajduje się na liście dozwolonych.")
    try:
        subprocess.Popen(command, shell=False, close_fds=True)
        return ToolResult(True, f"Uruchomiono: {key}.")
    except OSError as exc:
        return ToolResult(False, f"Nie udało się uruchomić aplikacji: {exc}")
