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
    memory.clear()
    assert memory.recent() == []


def test_reject_invalid_role(tmp_path):
    memory = Memory(tmp_path / "test.sqlite3")
    try:
        memory.add("root", "test")
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid role was accepted")
