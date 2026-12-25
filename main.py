from __future__ import annotations

import sys
from PySide6.QtCore import QThread, Signal
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox
)

from gierekbot.assistant import AIClient
from gierekbot.memory import Memory
from gierekbot.voice import speak_polish


class ReplyWorker(QThread):
    completed = Signal(str, str)
    failed = Signal(str)

    def __init__(self, ai: AIClient, messages: list[dict[str, str]], speak: bool = True):
        super().__init__()
        self.ai = ai
        self.messages = messages
        self.should_speak = speak

    def run(self):
        try:
            answer = self.ai.reply(self.messages)
            speech_status = ""
            if self.should_speak:
                try:
                    speak_polish(answer)
                except Exception as exc:
                    speech_status = f"Tekst działa, ale głos nie zadziałał: {exc}"
            self.completed.emit(answer, speech_status)
        except Exception as exc:
            self.failed.emit(str(exc))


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
        """)

        self.memory = Memory()
        self.ai = AIClient()
        self.worker: ReplyWorker | None = None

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
        title.setAlignment(QtAlignment.AlignCenter)
        layout.addWidget(title)

        subtitle = QLabel("Powiedz, czego potrzebujesz. Odpowiem na głos.")
        subtitle.setStyleSheet("color: #91a9c2; font-size: 16px;")
        subtitle.setAlignment(QtAlignment.AlignCenter)
        layout.addWidget(subtitle)

        self.answer = QLabel("Dzień dobry. Jestem GIEREKBOT.\nSłucham, proszę pana.")
        self.answer.setObjectName("answer")
        self.answer.setWordWrap(True)
        self.answer.setMinimumHeight(190)
        self.answer.setAlignment(QtAlignment.AlignVCenter | QtAlignment.AlignLeft)
        layout.addWidget(self.answer, 2)

        entry_row = QHBoxLayout()
        self.entry = QLineEdit()
        self.entry.setPlaceholderText("Wpisz polecenie lub pytanie…")
        self.entry.returnPressed.connect(self.send_message)
        self.send_button = QPushButton("ROZMAWIAJ")
        self.send_button.clicked.connect(self.send_message)
        entry_row.addWidget(self.entry, 1)
        entry_row.addWidget(self.send_button)
        layout.addLayout(entry_row)

        bottom = QHBoxLayout()
        local_note = QLabel("AI działa lokalnie • bez abonamentu i limitu zapytań")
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

    def send_message(self):
        message = self.entry.text().strip()
        if not message or (self.worker is not None and self.worker.isRunning()):
            return
        self.entry.clear()
        self.memory.add("user", message)
        self.status.setText("GIEREKBOT MYŚLI…")
        self.answer.setText("Proszę chwilę poczekać…")
        self.send_button.setEnabled(False)
        self.entry.setEnabled(False)

        self.worker = ReplyWorker(self.ai, self.memory.recent(), speak=True)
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

    def _worker_finished(self):
        self.worker = None
        self._unlock_controls()

    def _unlock_controls(self):
        self.send_button.setEnabled(True)
        self.entry.setEnabled(True)
        self.entry.setFocus()

    def clear_memory(self):
        answer = QMessageBox.question(
            self, "Potwierdzenie", "Usunąć całą lokalną pamięć rozmów?"
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.memory.clear()
            self.answer.setText("Pamięć została wyczyszczona. Zaczynamy od nowa.")


# Alias keeps alignment declarations readable without importing the full Qt namespace.
from PySide6.QtCore import Qt as QtAlignment


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
