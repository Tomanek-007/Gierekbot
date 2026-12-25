from __future__ import annotations

import sys
from pathlib import Path

from PySide6.QtCore import QThread, Signal, QTimer, Qt
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox
)
from platformdirs import user_data_dir
import numpy as np

_WHISPER_MODEL = None

from gierekbot.assistant import AIClient
from gierekbot.memory import Memory
from gierekbot.voice import speak_polish


class ReplyWorker(QThread):
    completed = Signal(str, str)
    failed = Signal(str)

    def __init__(self, ai: AIClient, messages: list[dict[str, str]]):
        super().__init__()
        self.ai = ai
        self.messages = messages

    def run(self):
        try:
            answer = self.ai.reply(self.messages)
            speech_status = ""
            try:
                speak_polish(answer)
            except Exception as exc:
                speech_status = f"Tekst działa, ale głos nie zadziałał: {exc}"
            self.completed.emit(answer, speech_status)
        except Exception as exc:
            self.failed.emit(str(exc))


class SpeechInputWorker(QThread):
    recognized = Signal(str)
    failed = Signal(str)

    def __init__(self, seconds: int = 8):
        super().__init__()
        self.seconds = seconds

    def run(self):
        try:
            import sounddevice as sd
            from faster_whisper import WhisperModel

            device = sd.query_devices(kind="input")
            sample_rate = int(device["default_samplerate"])
            audio = sd.rec(
                int(self.seconds * sample_rate),
                samplerate=sample_rate,
                channels=1,
                dtype="float32",
            )
            sd.wait()

            # Whisper expects mono 16 kHz audio; resample locally if the microphone
            # uses the more common 44.1/48 kHz rate.
            mono = audio.reshape(-1)
            if sample_rate != 16000:
                target_length = int(len(mono) * 16000 / sample_rate)
                mono = np.interp(
                    np.linspace(0, len(mono) - 1, target_length),
                    np.arange(len(mono)),
                    mono,
                ).astype(np.float32)

            global _WHISPER_MODEL
            if _WHISPER_MODEL is None:
                cache = Path(user_data_dir("GIEREKBOT", appauthor=False)) / "models"
                cache.mkdir(parents=True, exist_ok=True)
                _WHISPER_MODEL = WhisperModel(
                    "base",
                    device="cpu",
                    compute_type="int8",
                    download_root=str(cache),
                )
            segments, _ = _WHISPER_MODEL.transcribe(
                mono,
                language="pl",
                vad_filter=True,
                beam_size=3,
            )
            text = " ".join(segment.text.strip() for segment in segments).strip()
            if not text:
                raise RuntimeError("Nie rozpoznałem mowy. Proszę spróbować jeszcze raz.")
            self.recognized.emit(text)
        except ImportError as exc:
            self.failed.emit(
                "Brakuje modułu mikrofonu lub rozpoznawania mowy. "
                "Zainstaluj ponownie pełną paczkę GIEREKBOT."
            )
        except Exception as exc:
            self.failed.emit(f"Nie udało się rozpoznać mowy: {exc}")


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("GIEREKBOT ULTIMATE 2.0")
        self.resize(980, 680)
        self.setMinimumSize(720, 520)
        self.setStyleSheet("""
            QMainWindow, QWidget { background: #080d18; color: #e8f4ff; }
            QLabel#eyebrow { color: #56c8ff; font-size: 13px; letter-spacing: 3px; }
            QLabel#headline { color: #f2f8ff; font-size: 34px; font-weight: 700; }
            QLabel#answer { background: #101c2d; color: #e1efff; border: 1px solid #203d5d;
                border-radius: 18px; padding: 24px; font-size: 19px; }
            QLabel#status { color: #69d6ff; font-size: 14px; }
            QLineEdit { background: #101c2d; color: white; border: 1px solid #315779;
                border-radius: 14px; padding: 17px; font-size: 17px; }
            QPushButton { background: #087db5; color: white; border: 0;
                border-radius: 14px; padding: 15px 24px; font-size: 15px; font-weight: 700; }
            QPushButton:hover { background: #109bd8; }
            QPushButton:disabled { background: #26384b; color: #8294a8; }
            QPushButton#secondary { background: #17283b; border: 1px solid #315779; }
            QPushButton#mic { background: #145d53; border: 1px solid #2bb99b; }
            QPushButton#mic:hover { background: #197c6e; }
        """)

        self.memory = Memory()
        self.ai = AIClient()
        self.worker: QThread | None = None
        self.pending_voice_text = ""

        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(42, 34, 42, 30)
        layout.setSpacing(18)

        top = QHBoxLayout()
        brand = QLabel("GIEREKBOT  /  ASYSTENT OSOBISTY")
        brand.setObjectName("eyebrow")
        top.addWidget(brand)
        top.addStretch()
        self.status = QLabel("GOTOWY DO ROZMOWY")
        self.status.setObjectName("status")
        top.addWidget(self.status)
        layout.addLayout(top)

        layout.addStretch(1)
        title = QLabel("W czym mogę pomóc?")
        title.setObjectName("headline")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel("Naciśnij mikrofon i mów. GIEREKBOT odpowie głosem.")
        subtitle.setStyleSheet("color: #91a9c2; font-size: 16px;")
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)

        self.answer = QLabel("Dzień dobry. Jestem GIEREKBOT.\nSłucham, proszę pana.")
        self.answer.setObjectName("answer")
        self.answer.setWordWrap(True)
        self.answer.setMinimumHeight(190)
        self.answer.setAlignment(Qt.AlignVCenter | Qt.AlignLeft)
        layout.addWidget(self.answer, 2)

        entry_row = QHBoxLayout()
        self.entry = QLineEdit()
        self.entry.setPlaceholderText("Można też wpisać polecenie…")
        self.entry.returnPressed.connect(self.send_message)
        self.send_button = QPushButton("WYŚLIJ")
        self.send_button.clicked.connect(self.send_message)
        self.listen_button = QPushButton("🎙  MÓW (8 SEK.)")
        self.listen_button.setObjectName("mic")
        self.listen_button.clicked.connect(self.start_listening)
        entry_row.addWidget(self.listen_button)
        entry_row.addWidget(self.entry, 1)
        entry_row.addWidget(self.send_button)
        layout.addLayout(entry_row)

        bottom = QHBoxLayout()
        local_note = QLabel("AI, rozpoznawanie mowy i synteza głosu działają lokalnie")
        local_note.setStyleSheet("color: #6f879f; font-size: 12px;")
        bottom.addWidget(local_note)
        bottom.addStretch()
        clear_button = QPushButton("WYCZYŚĆ PAMIĘĆ")
        clear_button.setObjectName("secondary")
        clear_button.clicked.connect(self.clear_memory)
        bottom.addWidget(clear_button)
        layout.addLayout(bottom)
        layout.addStretch(1)

        self.setCentralWidget(root)

    def start_listening(self):
        if self.worker is not None and self.worker.isRunning():
            return
        self.pending_voice_text = ""
        self.status.setText("SŁUCHAM… MÓW TERAZ")
        self.answer.setText("Nagrywam przez 8 sekund. Proszę mówić wyraźnie.")
        self._lock_controls()
        self.worker = SpeechInputWorker(seconds=8)
        self.worker.recognized.connect(self.on_speech_recognized)
        self.worker.failed.connect(self.on_failed)
        self.worker.finished.connect(self._worker_finished)
        self.worker.start()

    def on_speech_recognized(self, text: str):
        self.pending_voice_text = text
        self.status.setText("ROZPOZNANO MOWĘ")
        self.answer.setText(f"Usłyszałem: {text}\n\nPrzygotowuję odpowiedź…")

    def send_message(self):
        message = self.entry.text().strip()
        if not message or (self.worker is not None and self.worker.isRunning()):
            return
        self.entry.clear()
        self.memory.add("user", message)
        self.status.setText("GIEREKBOT MYŚLI…")
        self.answer.setText("Proszę chwilę poczekać…")
        self._lock_controls()

        self.worker = ReplyWorker(self.ai, self.memory.recent())
        self.worker.completed.connect(self.on_completed)
        self.worker.failed.connect(self.on_failed)
        self.worker.finished.connect(self._worker_finished)
        self.worker.start()

    def on_completed(self, answer: str, speech_status: str):
        self.memory.add("assistant", answer)
        self.answer.setText(answer if not speech_status else answer + "\n\n" + speech_status)
        self.status.setText("GOTOWY DO ROZMOWY")

    def on_failed(self, error: str):
        self.answer.setText(error)
        self.status.setText("WYMAGA UWAGI")

    def _lock_controls(self):
        self.send_button.setEnabled(False)
        self.listen_button.setEnabled(False)
        self.entry.setEnabled(False)

    def _worker_finished(self):
        self.worker = None
        self.send_button.setEnabled(True)
        self.listen_button.setEnabled(True)
        self.entry.setEnabled(True)
        self.entry.setFocus()
        if self.pending_voice_text:
            recognized = self.pending_voice_text
            self.pending_voice_text = ""
            self.entry.setText(recognized)
            QTimer.singleShot(0, self.send_message)

    def clear_memory(self):
        answer = QMessageBox.question(
            self, "Potwierdzenie", "Usunąć całą lokalną pamięć rozmów?"
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.memory.clear()
            self.answer.setText("Pamięć została wyczyszczona. Zaczynamy od nowa.")


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
