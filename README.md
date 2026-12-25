# GIEREKBOT ULTIMATE 2.0

Polskojęzyczny asystent desktopowy dla Windows 11. Projekt jest rozwijany etapami; statusy funkcji są jawne i nie oznaczają testów, których faktycznie nie wykonano.

## Założenia

- Windows 11 x64, Python 3.11.
- Lekki klient desktopowy; ciężkie wnioskowanie przez konfigurowalnego dostawcę API.
- Klucze API poza repozytorium i plikiem EXE; konfiguracja lokalna.
- Lokalna pamięć SQLite.
- Narzędzia systemowe z listą dozwolonych operacji i potwierdzaniem działań ryzykownych.
- Rozpoznawanie haseł wywoławczych „GIEREK” oraz „EDWARDZIE”.
- Interfejs i komunikacja po polsku.

## Status

To jest początkowa struktura repozytorium. Nie ma jeszcze gotowego EXE ani instalatora. Pakiety Windows będą budowane przez GitHub Actions na runnerze Windows, a wyniki będą publikowane jako artefakty. Każdy test musi być wykonywany przez workflow; nie należy traktować samego pliku konfiguracyjnego jako dowodu zaliczenia testów.

## Budowanie

Uruchom workflow **Build GIEREKBOT for Windows** z zakładki Actions. Workflow sprawdza składnię i testy jednostkowe, a następnie pakuje aplikację PyInstaller. Instalator Inno Setup jest osobnym artefaktem.

## Bezpieczeństwo i prywatność

- Brak sekretów w repozytorium.
- Operacje na plikach/systemie ograniczone do jawnie zdefiniowanych narzędzi.
- Potwierdzenie wymagane przed usuwaniem, nadpisywaniem, instalacją i zmianami systemowymi.
- Brak wykonywania surowych poleceń powłoki z odpowiedzi modelu.
- Wskaźnik mikrofonu i jawny tryb prywatny.

## Licencje modeli

Przed dystrybucją modeli głosu należy sprawdzić ich warunki licencyjne. W szczególności nie dołączać wag z licencją niekomercyjną do komercyjnego wydania.
