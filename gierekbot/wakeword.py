from __future__ import annotations

import json
import queue
import shutil
import stat
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

from PySide6.QtCore import QThread, Signal

MODEL_NAME = "vosk-model-small-pl-0.22"
MODEL_URL = "https://alphacephei.com/vosk/models/vosk-model-small-pl-0.22.zip"
MAX_MODEL_BYTES = 500 * 1024 * 1024


def _safe_extract_model(archive: Path, root: Path) -> None:
    """Extract only regular files contained within root; reject traversal and links."""
    root_resolved = root.resolve()
    total_size = 0
    with zipfile.ZipFile(archive) as zipped:
        for info in zipped.infolist():
            member = PurePosixPath(info.filename)
            if member.is_absolute() or ".." in member.parts:
                raise RuntimeError("Archiwum modelu zawiera niedozwoloną ścieżkę.")
            mode = info.external_attr >> 16
            if stat.S_ISLNK(mode):
                raise RuntimeError("Archiwum modelu zawiera niedozwolony link symboliczny.")
            total_size += info.file_size
            if total_size > MAX_MODEL_BYTES:
                raise RuntimeError("Archiwum modelu przekracza limit rozpakowanego rozmiaru.")
            destination = (root / Path(*member.parts)).resolve()
            if destination != root_resolved and root_resolved not in destination.parents:
                raise RuntimeError("Archiwum modelu próbuje zapisać plik poza katalogiem modeli.")
        zipped.extractall(root)


def ensure_polish_model() -> Path:
    """Download the free Polish Vosk model once, then use it offline."""
    from platformdirs import user_data_dir

    root = Path(user_data_dir("GIEREKBOT", appauthor=False)) / "models"
    target = root / MODEL_NAME
    if (target / "conf" / "model.conf").is_file():
        return target
    root.mkdir(parents=True, exist_ok=True)
    archive = root / f"{MODEL_NAME}.zip"
    request = urllib.request.Request(MODEL_URL, headers={"User-Agent": "GIEREKBOT/2.0"})
    try:
        with urllib.request.urlopen(request, timeout=90) as response, archive.open("wb") as output:
            shutil.copyfileobj(response, output)
        _safe_extract_model(archive, root)
    except (OSError, zipfile.BadZipFile) as exc:
        raise RuntimeError("Nie udało się bezpiecznie pobrać lub rozpakować polskiego modelu mowy.") from exc
    finally:
        archive.unlink(missing_ok=True)
    if not (target / "conf" / "model.conf").is_file():
        raise RuntimeError("Pobrany model Vosk nie ma oczekiwanej struktury.")
    return target


class WakeWordWorker(QThread):
    """Always-on, local Polish wake-word listener. No recording duration cap."""
    command = Signal(str)
    state = Signal(str)
    failed = Signal(str)

    def __init__(self):
        super().__init__()
        self._stop = False
        self._busy = False

    def stop(self):
        self._stop = True

    def set_busy(self, busy: bool):
        self._busy = busy

    def run(self):
        try:
            import sounddevice as sd
            from vosk import Model, KaldiRecognizer, SetLogLevel

            SetLogLevel(-1)
            model_path = ensure_polish_model()
            model = Model(str(model_path))
            sample_rate = 16000
            audio_queue: queue.Queue[bytes] = queue.Queue(maxsize=80)

            def callback(indata, frames, time_info, status):
                if not self._stop:
                    try:
                        audio_queue.put_nowait(bytes(indata))
                    except queue.Full:
                        pass

            wake_phrases = [
                "edwardzie", "edward", "gierek", "giereku",
                "hej gierek", "hej edwardzie", "panie gierek",
            ]
            wake = KaldiRecognizer(model, sample_rate, json.dumps(wake_phrases, ensure_ascii=False))
            wake.SetWords(False)
            listening_for_command = False
            command_recognizer = None
            self.state.emit("CZEKA NA: EDWARDZIE LUB GIEREK")

            with sd.RawInputStream(
                samplerate=sample_rate, blocksize=4000, dtype="int16",
                channels=1, callback=callback,
            ):
                while not self._stop:
                    if self._busy:
                        while True:
                            try:
                                audio_queue.get_nowait()
                            except queue.Empty:
                                break
                        self.msleep(100)
                        continue
                    try:
                        chunk = audio_queue.get(timeout=0.25)
                    except queue.Empty:
                        continue

                    if not listening_for_command:
                        if wake.AcceptWaveform(chunk):
                            result = json.loads(wake.Result()).get("text", "").lower()
                        else:
                            result = json.loads(wake.PartialResult()).get("partial", "").lower()
                        normalized = result.replace("ł", "l")
                        if any(word in normalized for word in ("edward", "gierek")):
                            listening_for_command = True
                            command_recognizer = KaldiRecognizer(model, sample_rate)
                            command_recognizer.SetWords(False)
                            self.state.emit("SŁUCHAM PO WYWOŁANIU…")
                            continue
                    else:
                        if command_recognizer.AcceptWaveform(chunk):
                            text = json.loads(command_recognizer.Result()).get("text", "").strip()
                            if text:
                                self.command.emit(text)
                                self.state.emit("PRZETWARZAM POLECENIE…")
                                self._busy = True
                                listening_for_command = False
                                wake = KaldiRecognizer(model, sample_rate, json.dumps(wake_phrases, ensure_ascii=False))
                                wake.SetWords(False)
                            else:
                                listening_for_command = False
                                self.state.emit("CZEKA NA: EDWARDZIE LUB GIEREK")
        except Exception as exc:
            self.failed.emit(
                "Nasłuchiwanie nie wystartowało: " + str(exc)
                + ". Sprawdź mikrofon i połączenie przy pierwszym pobieraniu modelu."
            )
