from __future__ import annotations

import sys
import asyncio
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTextEdit, QMessageBox, QInputDialog
)

from gierekbot.assistant import AIClient
from gierekbot.memory import Memory
from gierekbot.config import load_config, save_config
from gierekbot.voice import speak_polish


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("GIEREKBOT ULTIMATE 2.0")
        self.resize(1100, 760)
        self.setStyleSheet("""
            QMainWindow, QWidget { background: #050b16; color: #b8eaff; }
            QLabel { color: #55cfff; font-size: 15px; }
            QTextEdit, QLineEdit { background: #09182a; color: #d7f5ff;
                border: 1px solid #176a9b; border-radius: 8px; padding: 9px; }
            QPushButton { background: #0c4265; color: white;
                border: 1px solid #22baff; border-radius: 8px; padding: 10px 18px; }
            QPushButton:hover { background: #12618d; }
        """)
        self.memory = Memory()
        self.ai = AIClient()
        self.config = load_config()
        self.last_answer = ""

        root = QWidget()
        layout = QVBoxLayout(root)
        header = QHBoxLayout()
        title = QLabel("GIEREKBOT  /  GEMINI 3.8 FLASH")
        title.setStyleSheet("font-size: 24px; font-weight: bold; letter-spacing: 2px;")
        header.addWidget(title)
        header.addStretch()
        self.status = QLabel("TRYB: GOTOWY")
        header.addWidget(self.status)
        layout.addLayout(header)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.append("GIEREKBOT ULTIMATE 2.0\nSłucham, proszę pana. W czym mogę pomóc?")
        for item in self.memory.recent():
            self.log.append(f"{item['role'].upper()}: {item['content']}")
        layout.addWidget(self.log, 1)

        send_row = QHBoxLayout()
        self.entry = QLineEdit()
        self.entry.setPlaceholderText("Wpisz polecenie...")
        self.entry.returnPressed.connect(self.send_message)
        send = QPushButton("WYŚLIJ")
        send.clicked.connect(self.send_message)
        send_row.addWidget(self.entry, 1)
        send_row.addWidget(send)
        layout.addLayout(send_row)

        footer = QHBoxLayout()
        key_button = QPushButton("USTAWIENIA GEMINI API")
        key_button.clicked.connect(self.set_api_key)
        speak_button = QPushButton("ODCZYTAJ ODPOWIEDŹ")
        speak_button.clicked.connect(self.speak_last)
        clear_button = QPushButton("WYCZYŚĆ PAMIĘĆ")
        clear_button.clicked.connect(self.clear_memory)
        footer.addWidget(key_button)
        footer.addWidget(speak_button)
        footer.addWidget(clear_button)
        footer.addStretch()
        layout.addLayout(footer)
        self.setCentralWidget(root)

    def send_message(self):
        message = self.entry.text().strip()
        if not message:
            return
        self.entry.clear()
        self.log.append(f"PROSZĘ PAN: {message}")
        self.memory.add("user", message)
        self.status.setText("TRYB: ANALIZA")
        QApplication.processEvents()
        try:
            answer = asyncio.run(self.ai.reply(self.memory.recent()))
        except Exception as exc:
            answer = f"Nie udało się połączyć z AI: {exc}"
        self.last_answer = answer
        self.log.append(f"GIEREKBOT: {answer}")
        self.memory.add("assistant", answer)
        self.status.setText("TRYB: GOTOWY")

    def speak_last(self):
        if not self.last_answer:
            QMessageBox.information(self, "Głos GIEREKBOT", "Najpierw uzyskaj odpowiedź AI.")
            return
        try:
            speak_polish(self.last_answer)
        except Exception as exc:
            QMessageBox.warning(self, "Głos GIEREKBOT", str(exc))

    def set_api_key(self):
        key, ok = QInputDialog.getText(
            self, "Google Gemini API", "Wklej klucz API z Google AI Studio:",
            QLineEdit.EchoMode.Password
        )
        if ok and key.strip():
            config = load_config()
            config["api_key"] = key.strip()
            save_config(config)
            self.log.append("GIEREKBOT: Zapisano lokalny klucz Gemini API.")

    def clear_memory(self):
        answer = QMessageBox.question(
            self, "Potwierdzenie", "Usunąć całą lokalną historię rozmów?"
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.memory.clear()
            self.log.clear()
            self.log.append("Pamięć rozmów została wyczyszczona.")


def main():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
