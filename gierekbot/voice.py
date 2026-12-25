from __future__ import annotations

import tempfile
import wave
from pathlib import Path


VOICE_NAME = "pl_PL-darkman-medium"


def _asset_dir() -> Path:
    import sys
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS) / "voices"
    return Path(__file__).resolve().parent.parent / "voices"


def speak_polish(text: str) -> None:
    """Generate and play Polish speech locally using Piper Darkman."""
    model = _asset_dir() / f"{VOICE_NAME}.onnx"
    if not model.is_file():
        raise RuntimeError("Brak modelu głosu Darkman. Zainstaluj pełną paczkę GIEREKBOT.")
    try:
        import winsound
        from piper import PiperVoice
    except ImportError as exc:
        raise RuntimeError("Brak składnika Piper TTS w instalacji.") from exc

    voice = PiperVoice.load(str(model))
    with tempfile.TemporaryDirectory(prefix="gierekbot-voice-") as temp:
        output = Path(temp) / "speech.wav"
        with wave.open(str(output), "wb") as wav_file:
            voice.synthesize_wav(text, wav_file)
        winsound.PlaySound(str(output), winsound.SND_FILENAME)


def stop_speech() -> None:
    """Stop currently playing Piper audio on Windows."""
    try:
        import winsound
        winsound.PlaySound(None, winsound.SND_PURGE)
    except (ImportError, RuntimeError):
        pass
