# GIEREKBOT ULTIMATE 2.0

Polskojęzyczny asystent desktopowy dla Windows 11. Docelowo ma działać jak zwykły asystent głosowy, a nie komunikator z listą dymków czatu.

## Wybrane bezpłatne silniki

- **AI: Gemma 4 12B przez Ollama, lokalnie.** To mocny otwarty model do pracy po polsku. Całe wnioskowanie odbywa się na komputerze. Nie ma opłat za tokeny, klucza API ani limitu liczby zapytań narzuconego przez dostawcę. Rzeczywiste tempo zależy od RAM/VRAM i procesora; model 12B wymaga odpowiednio mocnego komputera.
- **Głos: Piper TTS – pl_PL-darkman-medium.** Męski głos polski, synteza lokalna, bez opłat za minuty i bez limitu użycia. Model głosu i silnik są dołączane do paczki Windows.
- **Pamięć: SQLite** lokalnie na komputerze.

„Bez limitów” oznacza brak limitu usługodawcy i brak opłat za każde zapytanie. Lokalna praca nadal zależy od wydajności komputera, dostępnej pamięci, energii i miejsca na dysku.

## Pierwsze uruchomienie AI

1. Zainstaluj Ollama: https://ollama.com/download
2. Otwórz PowerShell i wykonaj: `ollama pull gemma4:12b`
3. Uruchom Ollama (zwykle działa w tle), a następnie GIEREKBOT.
4. Jeśli komputer nie mieści modelu 12B, trzeba dobrać mniejszy wariant do RAM/VRAM. Nie należy obiecywać tej samej jakości na słabszym sprzęcie.

Nie jest potrzebny klucz Gemini ani płatne konto API.

## Interfejs

Aplikacja ma ekran asystenta z jedną bieżącą odpowiedzią, bez historii w formie czatu. Odpowiedzi są automatycznie odczytywane głosem. Działanie AI odbywa się w wątku roboczym, więc oczekiwanie na model nie powinno zawieszać okna.

## Budowanie Windows

Workflow **Build GIEREKBOT for Windows** uruchamia testy, pobiera model głosu i buduje przenośny folder EXE. Wynik znajduje się w zakładce Actions → uruchomienie workflow → Artifacts. Nie ma jeszcze instalatora MSI/EXE.

## Status funkcji

- Ekran asystenta bez dymków czatu: wdrożony.
- Lokalna AI Ollama/Gemma: wdrożona; wymaga instalacji Ollama i pobrania modelu.
- Automatyczne odczytywanie odpowiedzi głosem Piper: wdrożone.
- Historia kontekstu w SQLite: wdrożona, ale nie jest wyświetlana jako czat.
- Mikrofon, rozpoznawanie polskiej mowy i słowo aktywujące „GIEREK”: następny etap.
- Przerywanie wypowiedzi, praca w tle, tray i autostart: do wykonania.
- Bezpieczny magazyn ustawień w Windows Credential Manager: do wykonania; klucz API nie jest już potrzebny.

## Bezpieczeństwo

Nie wykonujemy surowych poleceń powłoki z odpowiedzi modelu. Narzędzia systemowe muszą mieć jawne ograniczenia i potwierdzenia dla operacji destrukcyjnych.

## Licencje

Piper engine: GPL-3.0-or-later. Model głosu: dołączony MODEL_CARD oraz aktualna dokumentacja Piper określają licencję głosu. Licencje trzeba zachować w dystrybucji.
