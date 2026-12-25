from datetime import datetime, timedelta, timezone

import pytest

from gierekbot.memory import Memory


def test_round_trip(tmp_path):
    memory = Memory(tmp_path / "test.sqlite3")
    memory.add("user", "Cześć")
    memory.add("assistant", "Słucham, proszę pana.")
    assert memory.recent() == [
        {"role": "user", "content": "Cześć"},
        {"role": "assistant", "content": "Słucham, proszę pana."},
    ]


def test_clear(tmp_path):
    memory = Memory(tmp_path / "test.sqlite3")
    memory.add("user", "test")
    memory.remember_fact("Lubię kawę")
    memory.add_task("Kupić mleko")
    memory.add_reminder("Telefon", datetime.now(timezone.utc) - timedelta(minutes=1))
    memory.clear()
    assert memory.recent() == []
    assert memory.profile_facts() == []
    assert memory.tasks() == []
    assert memory.upcoming_reminders() == []


def test_reject_invalid_role(tmp_path):
    memory = Memory(tmp_path / "test.sqlite3")
    with pytest.raises(ValueError):
        memory.add("root", "test")


def test_profile_tasks_and_activity(tmp_path):
    memory = Memory(tmp_path / "test.sqlite3")
    memory.remember_fact("Mówię po polsku")
    memory.add_task("Zrobić kopię zapasową")
    memory.add("user", "Szukaj pogody")
    assert memory.profile_facts() == ["Mówię po polsku"]
    assert memory.tasks()[0]["title"] == "Zrobić kopię zapasową"
    assert memory.activity()[0]["content"] == "Szukaj pogody"


def test_reminders_due_and_acknowledge(tmp_path):
    memory = Memory(tmp_path / "test.sqlite3")
    reminder_id = memory.add_reminder(
        "Wypić wodę", datetime.now(timezone.utc) - timedelta(minutes=1)
    )
    assert memory.due_reminders()[0]["title"] == "Wypić wodę"
    memory.mark_reminder_notified(reminder_id)
    assert memory.due_reminders() == []
