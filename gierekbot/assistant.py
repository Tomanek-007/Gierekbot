from __future__ import annotations

import httpx

from .config import get_api_key

SYSTEM_PROMPT = (
    "Jesteś GIEREKBOT, uprzejmym polskim asystentem. "
    "Zwracaj się do użytkownika: Proszę pana. "
    "Nie wykonuj działań systemowych bez dedykowanego narzędzia i zgody."
)


class AIClient:
    """Minimal OpenAI-compatible client; endpoint/model are configured by the user."""

    def __init__(self, base_url: str = "https://openrouter.ai/api/v1",
                 model: str = "openai/gpt-4o-mini", timeout: float = 45.0):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    async def reply(self, messages: list[dict[str, str]]) -> str:
        key = get_api_key()
        if not key:
            raise RuntimeError(
                "Brak klucza API. Ustaw GIEREKBOT_API_KEY lub dodaj go w ustawieniach."
            )
        payload = {
            "model": self.model,
            "messages": [{"role": "system", "content": SYSTEM_PROMPT}, *messages],
            "temperature": 0.6,
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/chat/completions",
                headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
                json=payload,
            )
            response.raise_for_status()
            data = response.json()
        try:
            return str(data["choices"][0]["message"]["content"]).strip()
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("Dostawca AI zwrócił nieoczekiwaną odpowiedź.") from exc
