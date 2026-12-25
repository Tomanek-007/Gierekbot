from __future__ import annotations

import httpx
from .config import get_api_key

SYSTEM_PROMPT = (
    "Jesteś GIEREKBOT ULTIMATE 2.0, inteligentnym polskim asystentem desktopowym. "
    "Mów naturalnie po polsku, konkretnie i uprzejmie; zwracaj się do użytkownika: Proszę pana. "
    "Nie twierdź, że wykonałeś działanie systemowe, jeśli dedykowane narzędzie go nie potwierdziło. "
    "Nie generuj poleceń powłoki do bezpośredniego wykonania."
)


class AIClient:
    """Google Gemini API client. Default model: Gemini 3.8 Flash."""

    def __init__(self, model: str = "gemini-3.8-flash", timeout: float = 60.0):
        self.model = model
        self.timeout = timeout
        self.endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    async def reply(self, messages: list[dict[str, str]]) -> str:
        key = get_api_key()
        if not key:
            raise RuntimeError(
                "Brak klucza Gemini API. Utwórz go bezpłatnie w https://aistudio.google.com/apikey "
                "i dodaj w USTAWIENIA API."
            )
        contents = []
        for item in messages[-40:]:
            role = "model" if item.get("role") == "assistant" else "user"
            text = str(item.get("content", "")).strip()
            if text:
                contents.append({"role": role, "parts": [{"text": text}]})
        payload = {
            "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
            "contents": contents,
            "generationConfig": {"temperature": 0.65, "maxOutputTokens": 4096},
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                self.endpoint,
                headers={"x-goog-api-key": key, "Content-Type": "application/json"},
                json=payload,
            )
            if response.is_error:
                detail = response.text[:800]
                raise RuntimeError(f"Gemini API ({response.status_code}): {detail}")
            data = response.json()
        try:
            return "".join(
                part.get("text", "")
                for part in data["candidates"][0]["content"]["parts"]
            ).strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("Gemini zwrócił nieoczekiwaną odpowiedź.") from exc
