import httpx
import pytest

from gierekbot.push_notifications import send_push


def test_push_uses_auth_and_private_topic(monkeypatch):
    monkeypatch.setenv("GIEREKBOT_NTFY_SERVER", "https://push.example.test")
    monkeypatch.setenv("GIEREKBOT_NTFY_TOPIC", "a" * 32)
    monkeypatch.setenv("GIEREKBOT_NTFY_TOKEN", "tk_secret")
    captured = {}

    class Response:
        def raise_for_status(self): pass
        def json(self): return {"id": "event-123"}

    def fake_post(url, **kwargs):
        captured.update(url=url, **kwargs)
        return Response()

    monkeypatch.setattr(httpx, "post", fake_post)
    assert send_push("GIEREKBOT", "Test") == "event-123"
    assert captured["url"] == "https://push.example.test/" + "a" * 32
    assert captured["headers"]["Authorization"] == "Bearer tk_secret"
    assert captured["content"] == b"Test"


def test_push_rejects_non_https_remote_server(monkeypatch):
    monkeypatch.setenv("GIEREKBOT_NTFY_SERVER", "http://push.example.test")
    monkeypatch.setenv("GIEREKBOT_NTFY_TOPIC", "a" * 32)
    monkeypatch.setenv("GIEREKBOT_NTFY_TOKEN", "tk_secret")
    with pytest.raises(RuntimeError, match="HTTPS"):
        send_push("GIEREKBOT", "Test")


def test_push_requires_credentials(monkeypatch):
    for name in ("GIEREKBOT_NTFY_SERVER", "GIEREKBOT_NTFY_TOPIC", "GIEREKBOT_NTFY_TOKEN"):
        monkeypatch.delenv(name, raising=False)
    with pytest.raises(RuntimeError, match="Brak konfiguracji"):
        send_push("GIEREKBOT", "Test")
