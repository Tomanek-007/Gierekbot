from __future__ import annotations

import httpx

SYSTEM_PROMPT = (
    "Jesteś GIEREKBOT ULTIMATE 2.0, polskim asystentem głosowym na komputerze użytkownika. "
    "Rozmawiaj naturalnie, krótko, jasno i po polsku. Zwracaj się uprzejmie: Proszę pana. "
    "Nie udawaj, że wykonałeś czynność, której nie wykonało narzędzie. Nie wymyślaj wyników działań systemowych. "
    "Nie generuj poleceń powłoki do bezpośredniego wykonania. "
    "Jeśli użytkownik mówi 'zapamiętaj', potraktuj to jako prośbę o zapisanie informacji w lokalnej pamięci."
)


class AIClient:
    """Local Ollama client. No API key, cloud account, subscription or per-request quota."""

    def __init__(self, model: str = "gemma4:12b", timeout: float = 300.0):
        self.model = model
        self.timeout = timeout
        self.endpoint = "http://127.0.0.1:11434/api/chat"

    def reply(self, messages: list[dict[str, str]], memory_context: str = "") -> str:
        system = SYSTEM_PROMPT
        if memory_context:
            system += "\n\nKONTEKST Z PRYWATNEJ LOKALNEJ BAZY UŻYTKOWNIKA:\n" + memory_context
        contents = [{"role": "system", "content": system}]
        for item in messages[-30:]:
            role = "assistant" if item.get("role") == "assistant" else "user"
            content = str(item.get("content", "")).strip()
            if content:
                contents.append({"role": role, "content": content})

        try:
            response = httpx.post(
                self.endpoint,
                json={
                    "model": self.model,
                    "messages": contents,
                    "stream": False,
                    "options": {"temperature": 0.65, "num_predict": 2048},
                },
                timeout=self.timeout,
            )
        except httpx.ConnectError as exc:
            raise RuntimeError(
                "Nie znaleziono lokalnego Ollama. Zainstaluj Ollama z https://ollama.com/download "
                f"i pobierz model poleceniem: ollama pull {self.model}"
            ) from exc
        except httpx.TimeoutException as exc:
            raise RuntimeError("Lokalny model odpowiada zbyt długo. Spróbuj ponownie.") from exc

        if response.status_code == 404:
            raise RuntimeError(f"Nie znaleziono modelu {self.model}. Uruchom: ollama pull {self.model}")
        if response.is_error:
            raise RuntimeError(f"Ollama ({response.status_code}): {response.text[:600]}")
        try:
            answer = response.json()["message"]["content"].strip()
        except (KeyError, TypeError, ValueError) as exc:
            raise RuntimeError("Lokalny model zwrócił nieoczekiwaną odpowiedź.") from exc
        if not answer:
            raise RuntimeError("Lokalny model zwrócił pustą odpowiedź.")
        return answer
