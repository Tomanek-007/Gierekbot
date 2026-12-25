# GIEREKBOT ULTIMATE 2.0

Polskojęzyczny asystent desktopowy dla Windows 11. Rozwijany etapami; opis funkcji nie oznacza, że nieprzetestowane elementy są już gotowe.

## Wybrane silniki

- **AI: Google Gemini 3.8 Flash** przez Gemini API. Wybrany jako domyślny kompromis jakości, szybkości i dostępności bezpłatnego limitu API. Limity mogą się zmieniać i zależą od projektu Google.
- **Głos: Piper TTS – pl_PL-darkman-medium**. Męski głos polski, działa lokalnie i nie wysyła tekstu do usługi TTS. Model ma ok. 63 MB. Licencja datasetu głosu Darkman jest wskazana przez projekt Piper jako CC0 dla aktualnej wersji na liście komercyjnego użycia. Silnik Piper jest GPL-3.0-or-later; dołączamy MODEL_CARD do paczki.
- **Pamięć: SQLite** lokalnie na komputerze.

## Uruchomienie

1. Otwórz [Google AI Studio API keys](https://aistudio.google.com/apikey) i utwórz klucz Gemini API.
2. Uruchom GIEREKBOT i wybierz **USTAWIENIA GEMINI API**.
3. Wklej klucz. Nie publikuj go i nie umieszczaj w repozytorium.
4. Przycisk **ODCZYTAJ ODPOWIEDŹ** odtwarza odpowiedź głosem Darkman.

Bezpłatny poziom API podlega limitom i warunkom Google. Przed wysyłaniem danych prywatnych sprawdź warunki przetwarzania danych dla bezpłatnego poziomu. Nie włączaj płatnego rozliczania, jeśli chcesz pozostać przy zerowych kosztach.

## Budowanie Windows

Workflow **Build GIEREKBOT for Windows** uruchamia testy, pobiera model głosu i buduje przenośny folder EXE. Wynik znajduje się w zakładce Actions → uruchomienie workflow → Artifacts. Nie ma jeszcze instalatora MSI/EXE.

## Status funkcji

- GUI desktopowe, czat AI, historia SQLite: implementacja podstawowa.
- Gemini API: implementacja podstawowa; wymaga własnego klucza API.
- Piper Darkman: integracja i dołączanie modelu do paczki.
- Wake word GIEREK / EDWARDZIE, rozpoznawanie mowy, ciągła rozmowa, przerywanie wypowiedzi: do wykonania.
- Rozbudowana automatyzacja Windows, monitoring, tray, autostart, instalator i aktualizator: do wykonania.
- Bezpieczny magazyn klucza w Windows Credential Manager: do wykonania. Obecna wersja zapisuje klucz lokalnie w pliku konfiguracji użytkownika; zabezpiecz komputer i nie udostępniaj tego pliku.

## Bezpieczeństwo

Nie wykonujemy surowych poleceń powłoki z odpowiedzi modelu. Narzędzia systemowe muszą mieć jawne ograniczenia i potwierdzenia dla operacji destrukcyjnych. Klucze API nigdy nie trafiają do repozytorium.

## Licencje

Piper engine: GPL-3.0-or-later. Model głosu: sprawdź dołączony MODEL_CARD oraz aktualną dokumentację licencyjną Piper. Zasady komercyjnej dystrybucji zależą od całego łańcucha treningowego i licencji komponentów.
