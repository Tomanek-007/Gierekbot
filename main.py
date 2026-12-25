from __future__ import annotations

import sys

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QAction, QColor, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication, QMenu, QSystemTrayIcon, QWidget, QVBoxLayout,
    QLabel, QLineEdit, QPushButton, QMainWindow
)

from gierekbot.assistant import AIClient
from gierekbot.memory import Memory
from gierekbot.voice import speak_polish, stop_speech
from gierekbot.wakeword import WakeWordWorker


class ReplyWorker(QThread):
    completed = Signal(str)
    failed = Signal(str)

    def __init__(self, ai: AIClient, memory: Memory, message: str):
        super().__init__()
        self.ai, self.memory, self.message = ai, memory, message

    def run(self):
        try:
            self.memory.add("user", self.message)
            answer = self.ai.reply(self.memory.recent())
            self.memory.add("assistant", answer)
            speak_polish(answer)
            self.completed.emit(answer)
        except Exception as exc:
            self.failed.emit(str(exc))


class Orb(QWidget):
    """Small transparent desktop companion; no window frame or background."""
    clicked = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(76, 76)
        self.move(40, 180)
        self.state = "idle"
        self.setToolTip("GIEREKBOT — kliknij, aby otworzyć panel")

    def set_state(self, state: str):
        self.state = state.lower()
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        colors = {
            "idle": QColor("#27b8e8"),
            "cze": QColor("#27b8e8"),
            "słuch": QColor("#28d6a0"),
            "przet": QColor("#b68cff"),
            "odpow": QColor("#ffbd59"),
            "błąd": QColor("#ff5b6e"),
        }
        color = next((v for k, v in colors.items() if k in self.state), colors["idle"])
        painter.setPen(QPen(QColor(255, 255, 255, 210), 2))
        painter.setBrush(color)
        painter.drawEllipse(9, 9, 58, 58)
        painter.setPen(QPen(QColor("#071522"), 3))
        painter.drawEllipse(25, 25, 26, 26)
        painter.setBrush(QColor("#eafaff"))
        painter.drawEllipse(31, 31, 5, 5)
        painter.drawEllipse(41, 31, 5, 5)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()


class ControlPanel(QMainWindow):
    reply_finished = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("GIEREKBOT — panel")
        self.resize(520, 300)
        self.memory = Memory()
        self.ai = AIClient()
        self.worker = None
        root = QWidget()
        layout = QVBoxLayout(root)
        self.status = QLabel("Asystent działa w tle. Powiedz: „Edwardzie” lub „Gierek”.")
        self.status.setWordWrap(True)
        self.answer = QLabel("Czekam na słowo aktywujące.")
        self.answer.setWordWrap(True)
        self.entry = QLineEdit()
        self.entry.setPlaceholderText("Opcjonalnie wpisz polecenie…")
        send = QPushButton("Wyślij")
        send.clicked.connect(self.send_text)
        stop = QPushButton("Przerwij głos")
        stop.clicked.connect(stop_speech)
        layout.addWidget(self.status)
        layout.addWidget(self.answer, 1)
        layout.addWidget(self.entry)
        layout.addWidget(send)
        layout.addWidget(stop)
        self.setCentralWidget(root)

    def send_text(self):
        message = self.entry.text().strip()
        if message and (self.worker is None or not self.worker.isRunning()):
            self.entry.clear()
            self.start_reply(message)

    def start_reply(self, message: str):
        if self.worker is not None and self.worker.isRunning():
            return
        self.status.setText("GIEREKBOT PRACUJE…")
        self.answer.setText(message)
        self.worker = ReplyWorker(self.ai, self.memory, message)
        self.worker.completed.connect(self.on_completed)
        self.worker.failed.connect(self.on_failed)
        self.worker.finished.connect(self._finished)
        self.worker.start()

    def on_completed(self, answer: str):
        self.answer.setText(answer)
        self.status.setText("Gotowy. Nasłuchuję słowa aktywującego.")

    def on_failed(self, error: str):
        self.answer.setText(error)
        self.status.setText("Wystąpił problem.")

    def _finished(self):
        self.worker = None
        self.reply_finished.emit()


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    panel = ControlPanel()
    orb = Orb()
    orb.clicked.connect(panel.show)
    orb.show()

    tray = QSystemTrayIcon(app)
    tray.setToolTip("GIEREKBOT — aktywny")
    menu = QMenu()
    open_action = QAction("Otwórz panel", app)
    open_action.triggered.connect(panel.show)
    quit_action = QAction("Zakończ GIEREKBOT", app)
    quit_action.triggered.connect(app.quit)
    menu.addAction(open_action)
    menu.addSeparator()
    menu.addAction(quit_action)
    tray.setContextMenu(menu)
    tray.show()

    listener = WakeWordWorker()
    panel.reply_finished.connect(lambda: listener.set_busy(False))
    listener.state.connect(orb.set_state)
    listener.state.connect(panel.status.setText)
    listener.command.connect(panel.start_reply)
    listener.failed.connect(panel.on_failed)
    listener.start()

    def shutdown():
        listener.stop()
        listener.wait(5000)

    app.aboutToQuit.connect(shutdown)
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
