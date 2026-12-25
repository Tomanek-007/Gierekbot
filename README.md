# GIEREKBOT ULTIMATE 2.0

Polskojęzyczny asystent głosowy dla Windows 11. Po uruchomieniu nie otwiera dużego okna czatu: na pulpicie pozostaje mała, przezroczysta orbita bez tła. Pełny panel otwiera się dopiero po kliknięciu orbity lub z menu zasobnika systemowego.

## Jak rozmawiać

1. Uruchom GIEREKBOT i zezwól Windowsowi na dostęp do mikrofonu.
2. Powiedz **„Edwardzie”** albo **„Gierek”**.
3. Gdy orbita zmieni stan na nasłuchiwanie, wypowiedz polecenie. Nie ma limitu 8 sekund ani sztywnego limitu długości nagrania — wypowiedź kończy wykryta pauza.
4. Asystent przetworzy polecenie lokalnie i odczyta odpowiedź głosem.
5. Po odpowiedzi wraca do oczekiwania na słowo aktywujące.

Nasłuchiwanie działa ciągle, dopóki aplikacja jest uruchomiona. Menu w zasobniku systemowym pozwala otworzyć panel lub zakończyć aplikację. Kliknięcie orbity otwiera panel.

## Darmowe i lokalne komponenty

- **AI:** Ollama + Gemma 4 12B — bez klucza API, abonamentu i opłat za tokeny. Wymaga odpowiedniego sprzętu i jednorazowego pobrania modelu.
- **Wake word i rozpoznawanie mowy:** Vosk, model polski small-pl-0.22 (Apache 2.0), działa lokalnie. Model pobiera się automatycznie przy pierwszym uruchomieniu (około 53 MB).
- **Głos:** Piper TTS, polski głos męski pl_PL-darkman-medium, działa lokalnie.
- **Pamięć:** SQLite na komputerze.

„Bez limitów” oznacza brak abonamentu, limitu minut, limitu zapytań lub opłat za użycie po pobraniu modeli. Nie oznacza nieograniczonej wydajności: szybkość zależy od komputera, pamięci, mikrofonu i dostępnego miejsca. Pierwsze pobranie modeli wymaga internetu. Samo działanie rozpoznawania, AI i głosu odbywa się lokalnie.

## Instalacja AI

1. Zainstaluj Ollama: https://ollama.com/download
2. W PowerShell wykonaj: `ollama pull gemma4:12b`
3. Uruchom GIEREKBOT.

Jeżeli komputer nie ma odpowiedniej pamięci, dobierz mniejszy model Ollama do parametrów sprzętu.

## Sterowanie

- Orbita na pulpicie: stan nasłuchiwania; kliknięcie otwiera panel.
- Ikona w zasobniku systemowym: panel lub zakończenie programu.
- Pełny panel nie wyskakuje automatycznie po starcie.
- Nasłuchiwanie trwa do zakończenia aplikacji; wypowiedź jest zamykana na podstawie pauzy, nie limitu czasu.

## Budowanie

Workflow GitHub Actions uruchamia testy i buduje przenośny folder Windows. Artefakt pojawia się w Actions po udanym buildzie. To nie jest jeszcze instalator MSI.

## Bezpieczeństwo i prywatność

Audio jest przetwarzane lokalnie przez Vosk. Nie wysyłamy nagrań do chmury. Nie wykonujemy surowych poleceń powłoki z odpowiedzi modelu. Narzędzia systemowe wymagają jawnych ograniczeń i potwierdzeń dla operacji destrukcyjnych.
