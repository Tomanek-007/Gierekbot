from datetime import datetime

from gierekbot.local_actions import local_command, parse_reminder


def test_relative_reminder():
    parsed = parse_reminder("Przypomnij mi o herbacie za 15 minut")
    assert parsed is not None
    title, due = parsed
    assert title == "o herbacie"
    assert 14 * 60 < (due - datetime.now().astimezone()).total_seconds() < 16 * 60


def test_tomorrow_reminder():
    parsed = parse_reminder("przypomnij mi zadzwonić jutro o 09:30")
    assert parsed is not None
    assert parsed[0] == "zadzwonić"
    assert parsed[1].hour == 9 and parsed[1].minute == 30


def test_invalid_time_is_not_a_reminder():
    assert parse_reminder("przypomnij mi test jutro o 25:99") is None


def test_profile_and_task_commands():
    assert local_command("Zapamiętaj że lubię herbatę") == ("fact", "lubię herbatę")
    assert local_command("dodaj zadanie: zrobić backup") == ("task", "zrobić backup")
    assert local_command("oznacz zadanie 12 jako wykonane") == ("complete_task", "12")
    assert local_command("otwórz kalkulator") == ("app", "kalkulator")


def test_phone_commands():
    assert local_command("Wyślij SMS: jestem w drodze") == ("sms", "jestem w drodze")
    assert local_command("Zadzwoń do mnie i powiedz: czas na spotkanie") == (
        "call", "czas na spotkanie"
    )


def test_push_command():
    assert local_command("Wyślij powiadomienie: test na telefon") == ("push", "test na telefon")
