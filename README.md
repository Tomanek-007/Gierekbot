# GIEREKBOT ULTIMATE 2.0

Polskojęzyczny asystent desktopowy dla Windows 11. Docelowo działa jak zwykły asystent głosowy, a nie komunikator z listą dymków czatu.

## Wybrane bezpłatne silniki

- **AI: Gemma 4 12B przez Ollama, lokalnie.** Model działa na komputerze. Nie ma opłat za tokeny, klucza API ani limitu liczby zapytań narzuconego przez dostawcę. Wymaga odpowiedniej pamięci; wariant 12B jest przeznaczony dla komputerów z ok. 16 GB RAM/pamięci zunifikowanej lub odpowiednią pamięcią GPU.
- **Rozpoznawanie mowy: faster-whisper Base.** Polski model Whisper działa lokalnie na CPU. Przy pierwszym użyciu pobiera model (około 150 MB); potem rozpoznawanie nie wymaga internetu.
- **Głos: Piper TTS – pl_PL-darkman-medium.** Męski głos polski, synteza lokalna, bez opłat za minuty i bez limitu użycia.
- **Pamięć: SQLite** lokalnie na komputerze.

„Bez limitów” oznacza brak limitu usługodawcy i brak opłat za każde zapytanie. Lokalna praca nadal zależy od wydajności komputera, dostępnej pamięci, energii i miejsca na dysku.

## Pierwsze uruchomienie AI

1. Zainstaluj Ollama: https://ollama.com/download
2. Otwórz PowerShell i wykonaj: `ollama pull gemma4:12b`
3. Uruchom Ollama (zwykle działa w tle), a następnie GIEREKBOT.

Jeżeli komputer ma za mało pamięci, trzeba dobrać mniejszy wariant modelu do sprzętu. Nie należy oczekiwać takiej samej jakości i szybkości na słabszym komputerze.

## Rozmowa głosowa

- Przycisk **MÓW (8 SEK.)** nagrywa wypowiedź z domyślnego mikrofonu.
- faster-whisper rozpoznaje polską mowę lokalnie.
- GIEREKBOT przekazuje rozpoznany tekst do lokalnego modelu Gemma i automatycznie odczytuje odpowiedź głosem Darkman.
- Można też wpisać tekst. Ekran pokazuje tylko bieżącą odpowiedź, nie historię dymków czatu.
- Pierwsze użycie mikrofonu pobiera model Whisper Base do lokalnego katalogu danych aplikacji.

## Budowanie Windows

Workflow **Build GIEREKBOT for Windows** uruchamia testy, pobiera model głosu i buduje przenośny folder EXE. Wynik znajduje się w zakładce Actions → uruchomienie workflow → Artifacts. Nie ma jeszcze instalatora MSI/EXE.

## Status funkcji

- Ekran asystenta bez dymków czatu: wdrożony.
- Lokalna AI Ollama/Gemma: wdrożona; wymaga instalacji Ollama i pobrania modelu.
- Rozpoznawanie mowy z mikrofonu (8 sekund, język polski): wdrożone.
- Automatyczne odczytywanie odpowiedzi głosem Piper: wdrożone.
- Historia kontekstu w SQLite: wdrożona, ale nie jest wyświetlana jako czat.
- Słowo aktywujące „GIEREK”, ciągłe nasłuchiwanie i przerywanie wypowiedzi: następny etap.
- Praca w tle, tray i autostart: do wykonania.

## Bezpieczeństwo

Nie wykonujemy surowych poleceń powłoki z odpowiedzi modelu. Narzędzia systemowe muszą mieć jawne ograniczenia i potwierdzenia dla operacji destrukcyjnych.

## Licencje

Piper engine: GPL-3.0-or-later. Model głosu: dołączony MODEL_CARD oraz aktualna dokumentacja Piper określają licencję głosu. faster-whisper i Whisper mają osobne warunki licencyjne; zachowaj informacje licencyjne komponentów w dystrybucji.
