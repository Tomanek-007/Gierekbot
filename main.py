from __future__ import annotations

import os
import re
import sys
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import Qt, QThread, Signal, QTimer
from PySide6.QtGui import QAction, QColor, QPainter, QPen
from PySide6.QtWidgets import (
    QApplication, QMenu, QSystemTrayIcon, QWidget, QVBoxLayout,
    QHBoxLayout, QLabel, QLineEdit, QPushButton, QMainWindow,
    QMessageBox, QTextEdit
)

from gierekbot.assistant import AIClient
from gierekbot.local_actions import local_command
from gierekbot.memory import Memory
from gierekbot.voice import speak_polish, stop_speech
from gierekbot.tools import open_app
from gierekbot.wakeword import WakeWordWorker
from gierekbot.telephony import send_sms, place_call, remote_reminders_enabled
from gierekbot.push_notifications import send_push, push_enabled


class ReplyWorker(QThread):
    completed = Signal(str)
    failed = Signal(str)

    def __init__(self, ai: AIClient, memory: Memory, message: str):
        super().__init__()
        self.ai, self.memory, self.message = ai, memory, message

    def run(self):
        try:
            self.memory.add("user", self.message)
            facts = self.memory.profile_facts()
            tasks = self.memory.tasks()
            reminders = self.memory.upcoming_reminders()
            context = []
            if facts:
                context.append("Zapamiętane informacje o użytkowniku:\n- " + "\n- ".join(facts))
            if tasks:
                context.append("Otwarte zadania:\n- " + "\n- ".join(x["title"] for x in tasks))
            if reminders:
                context.append("Nadchodzące przypomnienia:\n- " + "\n- ".join(
                    f'{x["title"]} ({x["due_at"]})' for x in reminders
                ))
            answer = self.ai.reply(self.memory.recent(), "\n\n".join(context))
            self.memory.add("assistant", answer)
            speak_polish(answer)
            self.completed.emit(answer)
        except Exception as exc:
            self.failed.emit(str(exc))


class SpeechWorker(QThread):
    failed = Signal(str)

    def __init__(self, text: str):
        super().__init__()
        self.text = text

    def run(self):
        try:
            speak_polish(self.text)
        except Exception as exc:
            self.failed.emit(str(exc))


class Orb(QWidget):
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
            "idle": QColor("#27b8e8"), "cze": QColor("#27b8e8"),
            "słuch": QColor("#28d6a0"), "przet": QColor("#b68cff"),
            "odpow": QColor("#ffbd59"), "błąd": QColor("#ff5b6e"),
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


class DesktopNotice(QWidget):
    """Dismissible sticky reminder card on the desktop."""
    def __init__(self, title: str, message: str):
        super().__init__()
        self.setWindowFlags(
            Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.FramelessWindowHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(
            "QWidget{background:#142338;color:#eff7ff;border:1px solid #47749b;border-radius:14px;}"
            "QLabel{border:0;font-size:14px;} QPushButton{background:#245477;color:white;"
            "border:0;border-radius:7px;padding:6px 12px;}"
        )
        layout = QVBoxLayout(self)
        heading = QLabel("GIEREKBOT — PRZYPOMNIENIE")
        heading.setStyleSheet("font-weight:700;color:#7bd7ff;")
        body = QLabel(f"{title}\n{message}")
        body.setWordWrap(True)
        close = QPushButton("Zamknij")
        close.clicked.connect(self.close)
        layout.addWidget(heading)
        layout.addWidget(body)
        layout.addWidget(close, alignment=Qt.AlignmentFlag.AlignRight)
        self.setFixedWidth(340)
        self.adjustSize()
        screen = QApplication.primaryScreen().availableGeometry()
        self.move(screen.right() - self.width() - 24, screen.bottom() - self.height() - 55)


class ControlPanel(QMainWindow):
    reply_finished = Signal()

    def __init__(self):
        super().__init__()
        self.setWindowTitle("GIEREKBOT — panel")
        self.resize(560, 420)
        self.memory = Memory()
        self.ai = AIClient()
        self.worker = None
        self.speech_worker = None
        root = QWidget()
        layout = QVBoxLayout(root)
        self.status = QLabel("Asystent działa w tle. Powiedz: „Edwardzie” lub „Gierek”.")
        self.status.setWordWrap(True)
        self.answer = QLabel("Czekam na słowo aktywujące.")
        self.answer.setWordWrap(True)
        self.answer.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.entry = QLineEdit()
        self.entry.setPlaceholderText(
            "Np. „przypomnij mi o spotkaniu za 20 minut” albo „zapamiętaj że…”"
        )
        self.entry.returnPressed.connect(self.send_text)
        send = QPushButton("Wyślij")
        send.clicked.connect(self.send_text)
        stop = QPushButton("Przerwij głos")
        stop.clicked.connect(stop_speech)
        database = QPushButton("Moja baza danych")
        database.clicked.connect(self.show_database)
        row = QHBoxLayout()
        row.addWidget(send)
        row.addWidget(stop)
        row.addWidget(database)
        layout.addWidget(self.status)
        layout.addWidget(self.answer, 1)
        layout.addWidget(self.entry)
        layout.addLayout(row)
        self.setCentralWidget(root)
        self.tray = None
        self.notices: list[DesktopNotice] = []
        self.reminder_timer = QTimer(self)
        self.reminder_timer.timeout.connect(self.check_reminders)
        self.reminder_timer.start(10000)

    def set_tray(self, tray):
        self.tray = tray

    def send_text(self):
        message = self.entry.text().strip()
        if message and (self.worker is None or not self.worker.isRunning()):
            self.entry.clear()
            self.start_reply(message)

    def start_reply(self, message: str):
        if self.worker is not None and self.worker.isRunning():
            return
        action = local_command(message)
        if action:
            kind, payload = action
            phone_failed = False
            if kind == "fact":
                self.memory.remember_fact(payload)
                answer = "Zapamiętałem tę informację w lokalnej bazie danych."
            elif kind == "task":
                task_id = self.memory.add_task(payload)
                answer = f"Dodałem zadanie numer {task_id} do lokalnej listy."
            elif kind == "complete_task":
                self.memory.complete_task(int(payload))
                answer = f"Oznaczyłem zadanie numer {payload} jako wykonane."
            elif kind == "push":
                try:
                    result = send_push("GIEREKBOT", payload)
                    answer = "Wysłano prywatne powiadomienie internetowe. Identyfikator: " + result
                except Exception as exc:
                    phone_failed = True
                    answer = f"Nie udało się wysłać powiadomienia: {exc}"
            elif kind in {"sms", "call"}:
                try:
                    result = send_sms(payload) if kind == "sms" else place_call(payload)
                    answer = ("Wysłano SMS." if kind == "sms" else "Zainicjowano połączenie telefoniczne.") + f" Identyfikator: {result}"
                except Exception as exc:
                    phone_failed = True
                    answer = f"Nie udało się wykonać operacji telefonicznej: {exc}"
            elif kind == "app":
                result = open_app(payload)
                answer = result.message
                if not result.ok:
                    self.memory.add("user", message)
                    self.answer.setText(answer)
                    self.status.setText("Nie wykonano polecenia.")
                    self.reply_finished.emit()
                    return
            else:
                from datetime import datetime
                title, due = payload.split("|", 1)
                due_at = datetime.fromisoformat(due)
                self.memory.add_reminder(title, due_at)
                answer = f"Utworzyłem lokalne przypomnienie: {title}. Termin: {due_at.astimezone().strftime('%d.%m.%Y %H:%M')}."
            self.memory.add("user", message)
            self.memory.add("assistant", answer)
            self.answer.setText(answer)
            if kind in {"sms", "call", "push"}:
                self.status.setText("Błąd usługi online." if phone_failed else "Powiadomienie wysłane online.")
            else:
                self.status.setText("Zapisano lokalnie — bez chmury.")
            self.speech_worker = SpeechWorker(answer)
            self.speech_worker.failed.connect(self.on_failed)
            self.speech_worker.finished.connect(self.reply_finished.emit)
            self.speech_worker.start()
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

    def check_reminders(self):
        for reminder in self.memory.due_reminders():
            self.memory.mark_reminder_notified(reminder["id"])
            title = "Czas na: " + reminder["title"]
            if self.tray and self.tray.isVisible():
                self.tray.showMessage("GIEREKBOT", title, QSystemTrayIcon.MessageIcon.Information, 15000)
            notice = DesktopNotice(title, "To przypomnienie z Twojej lokalnej bazy.")
            self.notices.append(notice)
            notice.destroyed.connect(lambda _=None, item=notice: self._drop_notice(item))
            notice.show()
            if push_enabled():
                try:
                    send_push("GIEREKBOT", "Masz nowe przypomnienie. Otwórz aplikację GIEREKBOT, aby sprawdzić szczegóły.")
                except Exception as exc:
                    if self.tray and self.tray.isVisible():
                        self.tray.showMessage("GIEREKBOT", f"Nie udało się wysłać powiadomienia internetowego: {exc}")
            if remote_reminders_enabled():
                try:
                    send_sms(f"GIEREKBOT — przypomnienie: {title}")
                except Exception as exc:
                    if self.tray and self.tray.isVisible():
                        self.tray.showMessage("GIEREKBOT", f"Nie udało się wysłać SMS: {exc}")

    def _drop_notice(self, notice):
        if notice in self.notices:
            self.notices.remove(notice)

    def show_database(self):
        facts = self.memory.profile_facts()
        tasks = self.memory.tasks(include_done=True)
        reminders = self.memory.upcoming_reminders()
        activity = self.memory.activity(30)
        sections = ["ZAPAMIĘTANE INFORMACJE", *(f"• {x}" for x in facts)]
        sections += ["", "ZADANIA", *(f"• [{'x' if x['done'] else ' '}] {x['id']}. {x['title']}" for x in tasks)]
        sections += ["", "PRZYPOMNIENIA", *(f"• {x['title']} — {x['due_at']}" for x in reminders)]
        sections += ["", "OSTATNIA AKTYWNOŚĆ / ROZMOWY", *(f"• {x['created_at']}: {x['content']}" for x in activity)]
        dialog = QMessageBox(self)
        dialog.setWindowTitle("GIEREKBOT — lokalna baza danych")
        dialog.setText("Dane są przechowywane lokalnie na tym komputerze.")
        details = QTextEdit()
        details.setReadOnly(True)
        details.setPlainText("\n".join(sections))
        details.setMinimumSize(500, 380)
        dialog.layout().addWidget(details, 1, 0, 1, dialog.layout().columnCount())
        dialog.setStandardButtons(QMessageBox.StandardButton.Close)
        dialog.exec()


def set_autostart(enabled: bool) -> None:
    if sys.platform != "win32":
        return
    import winreg
    if getattr(sys, "frozen", False):
        command = f'"{sys.executable}"'
    else:
        script = str(Path(__file__).resolve())
        command = f'"{sys.executable}" "{script}"'
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE) as key:
        if enabled:
            winreg.SetValueEx(key, "GIEREKBOT", 0, winreg.REG_SZ, command)
        else:
            try:
                winreg.DeleteValue(key, "GIEREKBOT")
            except FileNotFoundError:
                pass


def is_autostart_enabled() -> bool:
    if sys.platform != "win32":
        return False
    import winreg
    try:
        with winreg.OpenKey(
            winreg.HKEY_CURRENT_USER,
            r"Software\Microsoft\Windows\CurrentVersion\Run",
        ) as key:
            winreg.QueryValueEx(key, "GIEREKBOT")
            return True
    except OSError:
        return False


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    panel = ControlPanel()
    orb = Orb()
    orb.clicked.connect(panel.show)
    orb.show()

    tray = QSystemTrayIcon(app)
    tray.setToolTip("GIEREKBOT — aktywny")
    panel.set_tray(tray)
    menu = QMenu()
    open_action = QAction("Otwórz panel", app)
    open_action.triggered.connect(panel.show)
    startup_action = QAction("Uruchamiaj przy starcie Windows", app)
    startup_action.setCheckable(True)
    startup_action.setChecked(is_autostart_enabled())
    def toggle_startup(checked):
        try:
            set_autostart(checked)
            tray.showMessage("GIEREKBOT", "Autostart włączony." if checked else "Autostart wyłączony.")
        except OSError as exc:
            startup_action.setChecked(not checked)
            tray.showMessage("GIEREKBOT", f"Nie udało się zmienić autostartu: {exc}")
    startup_action.toggled.connect(toggle_startup)
    quit_action = QAction("Zakończ GIEREKBOT", app)
    quit_action.triggered.connect(app.quit)
    menu.addAction(open_action)
    menu.addAction(startup_action)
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
