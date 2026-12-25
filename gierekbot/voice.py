from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

VOICE_NAME = "pl_PL-darkman-medium"


def _asset_dir() -> Path:
    import sys
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS) / "voices"
    return Path(__file__).resolve().parent.parent / "voices"


def speak_polish(text: str) -> None:
    """Speak using the free, local Polish male Piper Darkman voice."""
    model = _asset_dir() / f"{VOICE_NAME}.onnx"
    if not model.is_file():
        raise RuntimeError("Brak modelu głosu Darkman. Zainstaluj pełną paczkę GIEREKBOT.")
    try:
        import winsound
    except ImportError as exc:
        raise RuntimeError("Synteza głosu jest obecnie obsługiwana w Windows.") from exc

    with tempfile.TemporaryDirectory(prefix="gierekbot-voice-") as temp:
        output = Path(temp) / "speech.wav"
        command = [
            os.environ.get("GIEREKBOT_PIPER", "piper"),
            "--model", str(model),
            "--output_file", str(output),
        ]
        try:
            subprocess.run(
                command, input=text, text=True, encoding="utf-8",
                capture_output=True, check=True, timeout=120,
            )
        except FileNotFoundError as exc:
            raise RuntimeError("Nie znaleziono silnika Piper TTS w instalacji.") from exc
        except subprocess.CalledProcessError as exc:
            raise RuntimeError(f"Piper TTS nie powiódł się: {exc.stderr[-500:]}") from exc
        winsound.PlaySound(str(output), winsound.SND_FILENAME)
