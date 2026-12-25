# GIEREKBOT ULTIMATE 2.0

Polskojęzyczny asystent głosowy dla Windows 11. Po uruchomieniu pokazuje małą, przezroczystą orbitę bez tła; duży panel otwiera się dopiero po kliknięciu orbity lub ikony w zasobniku systemowym.

## Rozmowa głosowa

- Powiedz **„Edwardzie”** albo **„Gierek”**, a następnie wypowiedz polecenie.
- Nasłuchiwanie nie ma limitu 8 sekund; Vosk rozpoznaje koniec wypowiedzi po pauzie.
- Po odpowiedzi asystent wraca do oczekiwania na słowo aktywujące.
- Mikrofon, wake word, AI i synteza głosu działają lokalnie po pobraniu modeli.

## Lokalna baza danych

SQLite przechowuje na komputerze:
- rozmowy i prośby wyszukiwania (lokalny dziennik aktywności),
- informacje, które użytkownik jawnie każe zapamiętać,
- zadania,
- przypomnienia wraz z terminem.

Przykładowe polecenia:
- `Zapamiętaj że wolę krótkie odpowiedzi`
- `Dodaj zadanie: zrobić kopię zapasową`
- `Przypomnij mi o spotkaniu za 20 minut`
- `Przypomnij mi zadzwonić jutro o 09:30`

Przypomnienia działają offline, gdy GIEREKBOT jest uruchomiony. Po terminie wyświetlają powiadomienie Windows i przypiętą do pulpitu kartę, którą można zamknąć. Po ponownym uruchomieniu programu zaległe, jeszcze niepokazane przypomnienia zostaną wyświetlone. Nie jest to usługa działająca, gdy komputer jest wyłączony.

Przycisk **Moja baza danych** pokazuje zapisane informacje, zadania, przypomnienia i ostatnią aktywność. **Wyczyść pamięć** usuwa wszystkie dane lokalne.

## Darmowe lokalne silniki

- **AI:** Ollama + Gemma 4 12B — bez klucza API, abonamentu i opłat za tokeny. Wymaga sprzętu o odpowiedniej wydajności i jednorazowego pobrania modelu.
- **Wake word i rozpoznawanie mowy:** Vosk, polski model small-pl-0.22, działa offline po pierwszym pobraniu.
- **Głos:** Piper TTS, polski głos męski pl_PL-darkman-medium.
- **Baza:** SQLite, bez zewnętrznego serwera.

Brak limitu operatora nie oznacza nieograniczonej wydajności: szybkość zależy od komputera, pamięci i mikrofonu. Pierwsze pobranie modeli wymaga internetu. Aplikacja nie wysyła nagrań do chmury.

## Powiadomienia i telefon

GIEREKBOT pokazuje lokalne powiadomienia Windows i kartę na pulpicie. Dodatkowo można włączyć **opcjonalne powiadomienia SMS i połączenia głosowe online** przez Twilio. To usługa zewnętrzna, zwykle płatna według cennika operatora; nie jest to połączenie end-to-end encrypted. Twilio otrzymuje numer odbiorcy i treść wiadomości/komunikatu. GIEREKBOT nie nagrywa połączeń.

Konfiguracja (zalecana, z użyciem Magazynu poświadczeń Windows 11): uruchom w katalogu projektu `python -m gierekbot.telephony_setup`. Konfigurator pobierze dane od Ciebie, ukryje wpisywany sekret API i zapisze ustawienia w Windows Credential Manager — nie w plikach projektu ani repozytorium. Zmienne środowiskowe o poniższych nazwach mogą tymczasowo nadpisać zapisane wartości:
- `GIEREKBOT_TWILIO_ACCOUNT_SID` — Account SID konta Twilio.
- `GIEREKBOT_TWILIO_API_KEY` — SID klucza API.
- `GIEREKBOT_TWILIO_API_SECRET` — sekret klucza API.
- `GIEREKBOT_TWILIO_FROM` — Twilio-owy numer nadawcy, w formacie E.164.
- `GIEREKBOT_PHONE_TO` — Twój numer docelowy, w formacie E.164.
- `GIEREKBOT_REMOTE_REMINDERS=1` — włącza SMS dla lokalnych przypomnień.

Po skonfigurowaniu można powiedzieć: `Wyślij SMS: testowa wiadomość` albo `Zadzwoń do mnie i powiedz: test połączenia`. Każde połączenie głosowe jest inicjowane wyłącznie na jawne polecenie; przypomnienia wysyłają SMS tylko po włączeniu flagi. Odbiorca jest stały i pobierany z lokalnej konfiguracji — polecenie nie może podmienić numeru. Twilio wymaga aktywnego konta, numeru nadawcy, zgodności z wymaganiami kraju i środków/limitu konta. Dokumentacja: https://www.twilio.com/docs/voice/api oraz https://www.twilio.com/docs/messaging/api/message-resource.

Dla prywatności: nie zapisuj sekretów w plikach projektu, nie wklejaj ich do czatu ani do GitHub. Repozytorium zawiera kod i jest obecnie publiczne; jeśli chcesz ukryć sam kod, trzeba osobno zmienić widoczność repozytorium na prywatną. Samo ustawienie repo prywatnego nie zastępuje ochrony sekretów.

## Autostart

W menu ikony zasobnika systemowego można włączyć lub wyłączyć uruchamianie GIEREKBOT-a przy logowaniu do Windows. Opcja zmienia wpis tylko dla bieżącego konta użytkownika.

## Instalacja AI

1. Zainstaluj Ollama: https://ollama.com/download
2. W PowerShell wykonaj: `ollama pull gemma4:12b`
3. Uruchom GIEREKBOT.

Jeżeli komputer nie ma odpowiedniej pamięci, należy dobrać mniejszy model do sprzętu.

## Budowanie

GitHub Actions uruchamia testy i buduje przenośny folder Windows. Artefakt pojawia się w Actions po udanym buildzie.

## Bezpieczeństwo

Nie wykonujemy surowych poleceń powłoki z odpowiedzi modelu. Dane osobiste pozostają w lokalnym pliku SQLite w katalogu danych użytkownika Windows. Użytkownik może je obejrzeć i wyczyścić z panelu.
