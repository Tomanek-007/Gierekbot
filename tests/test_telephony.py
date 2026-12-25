import httpx
import pytest

from gierekbot.telephony import place_call, send_sms


def configure(monkeypatch):
    monkeypatch.setenv("GIEREKBOT_TWILIO_ACCOUNT_SID", "AC" + "1" * 32)
    monkeypatch.setenv("GIEREKBOT_TWILIO_API_KEY", "SK" + "2" * 32)
    monkeypatch.setenv("GIEREKBOT_TWILIO_API_SECRET", "secret-for-test")
    monkeypatch.setenv("GIEREKBOT_TWILIO_FROM", "+48111111111")
    monkeypatch.setenv("GIEREKBOT_PHONE_TO", "+48222222222")


class Response:
    def raise_for_status(self):
        return None

    def json(self):
        return {"sid": "SM-test"}


def test_sms_uses_only_configured_recipient(monkeypatch):
    configure(monkeypatch)
    captured = {}

    def fake_post(url, **kwargs):
        captured.update(url=url, **kwargs)
        return Response()

    monkeypatch.setattr(httpx, "post", fake_post)
    assert send_sms("Test wiadomości") == "SM-test"
    assert captured["data"]["To"] == "+48222222222"
    assert captured["data"]["From"] == "+48111111111"
    assert captured["auth"] == ("SK" + "2" * 32, "secret-for-test")


def test_call_escapes_xml_and_uses_polish_voice(monkeypatch):
    configure(monkeypatch)
    captured = {}

    def fake_post(url, **kwargs):
        captured.update(url=url, **kwargs)
        return Response()

    monkeypatch.setattr(httpx, "post", fake_post)
    assert place_call("A&B <test>") == "SM-test"
    twiml = captured["data"]["Twiml"]
    assert "A&amp;B &lt;test&gt;" in twiml
    assert 'language="pl-PL" voice="Polly.Jan"' in twiml
    assert captured["data"]["To"] == "+48222222222"


def test_phone_requires_configuration(monkeypatch):
    for name in (
        "GIEREKBOT_TWILIO_ACCOUNT_SID", "GIEREKBOT_TWILIO_API_KEY",
        "GIEREKBOT_TWILIO_API_SECRET", "GIEREKBOT_TWILIO_FROM",
        "GIEREKBOT_PHONE_TO",
    ):
        monkeypatch.delenv(name, raising=False)
    with pytest.raises(RuntimeError, match="Brak konfiguracji"):
        send_sms("test")


def test_rejects_empty_or_oversized_sms(monkeypatch):
    configure(monkeypatch)
    with pytest.raises(ValueError):
        send_sms(" ")
    with pytest.raises(ValueError):
        send_sms("x" * 1501)
