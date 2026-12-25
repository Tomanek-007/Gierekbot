# GIEREKBOT ULTIMATE 2.0

Polskojęzyczny asystent głosowy dla Windows 11. Po uruchomieniu pokazuje małą, przezroczystą orbitę bez tła; duży panel otwiera się dopiero po kliknięciu orbity lub ikony w zasobniku systemowym.

## Rozmowa głosowa

- Powiedz **„Edwardzie”** albo **„Gierek”**, a następnie wypowiedz polecenie.
- Nasłuchiwanie nie ma limitu 8 sekund; Vosk rozpoznaje koniec wypowiedzi po pauzie.
- Po odpowiedzi asystent wraca do oczekiwania na słowo aktywujące.
- Mikrofon, wake word, AI i synteza głosu działają lokalnie po pobraniu modeli.

## Lokalna baza danych

SQLite przechowuje rozmowy, jawnie zapamiętane informacje, zadania i przypomnienia. Przykładowe polecenia:
- `Zapamiętaj że wolę krótkie odpowiedzi`
- `Dodaj zadanie: zrobić kopię zapasową`
- `Przypomnij mi o spotkaniu za 20 minut`
- `Przypomnij mi zadzwonić jutro o 09:30`

Przypomnienia lokalne działają offline, gdy GIEREKBOT jest uruchomiony. Po terminie wyświetlają powiadomienie Windows i przypiętą kartę na pulpicie. Po ponownym uruchomieniu programu zaległe, jeszcze niepokazane przypomnienia zostaną wyświetlone. Nie jest to usługa działająca, gdy komputer jest wyłączony.

## Darmowe lokalne silniki

- **AI:** Ollama + Gemma 4 12B — bez klucza API i opłat za tokeny; wymaga sprzętu o odpowiedniej wydajności i pobrania modelu.
- **Wake word i rozpoznawanie mowy:** Vosk, polski model small-pl-0.22, działa offline po pierwszym pobraniu.
- **Głos:** Piper TTS, polski głos pl_PL-darkman-medium.
- **Baza:** SQLite.

## Powiadomienia na telefon — bez SMS i abonamentu za wiadomość

Zalecana alternatywa dla płatnych SMS-ów to **własny serwer ntfy**. GIEREKBOT wysyła powiadomienia push przez HTTPS do prywatnego serwera, a aplikacja ntfy na telefonie odbiera je. Przy własnym serwerze nie ma limitu wiadomości naliczanego przez operatora SMS; rzeczywiste ograniczenia to zasoby serwera, łącze internetowe i system operacyjny telefonu. Dokumentacja: https://docs.ntfy.sh/subscribe/phone/ i https://docs.ntfy.sh/config/.

Na Androidzie zalecana jest aplikacja ntfy z F-Droid, która nie korzysta z Firebase/Google Push i utrzymuje połączenie w tle — może to zużywać baterię. Na iOS natychmiastowe powiadomienia zależą od infrastruktury Apple/APNs. Powiadomienia internetowe nie są SMS-em i nie dzwonią na zwykły numer.

### Konfiguracja ntfy

1. Postaw własny serwer ntfy (np. na NAS/VPS/komputerze), wystaw go przez HTTPS i skonfiguruj uwierzytelnianie. Nie używaj publicznego, łatwego do odgadnięcia tematu.
2. Utwórz konto/token z prawem publikowania i subskrypcji tylko potrzebnego tematu.
3. Na telefonie zainstaluj ntfy, dodaj własny serwer i zasubskrybuj temat.
4. W Windows uruchom `python -m pip install -r requirements.txt`, a następnie `python -m gierekbot.telephony_setup`. Konfigurator zapisze adres serwera, tajny temat i token w Windows Credential Manager.
5. Powiedz: `Wyślij powiadomienie: test na telefon`.

GIEREKBOT wysyła treść przypomnienia na pulpit lokalnie, ale na telefon wysyła domyślnie neutralną wiadomość bez szczegółów: „Masz nowe przypomnienie”. Jawnie wydane polecenie „Wyślij powiadomienie” przesyła podaną treść.

**Prywatność:** ntfy korzysta z HTTPS i tokenu dostępu, ale standardowy transport ntfy nie zapewnia szyfrowania end-to-end treści wiadomości. Własny serwer ogranicza dostęp operatora usługi, ale administrator serwera nadal może zobaczyć treść. Dlatego nie wysyłamy w automatycznych przypomnieniach poufnych szczegółów. Długi, losowy temat nie zastępuje uwierzytelniania. Chroń token i nie publikuj go w repozytorium.

## SMS i połączenia telefoniczne (opcjonalne)

Jeśli potrzebujesz tradycyjnego SMS lub połączenia na numer komórkowy, pozostaje opcjonalna integracja Twilio. Jest to usługa zewnętrzna, zwykle płatna; nie jest szyfrowana end-to-end. Numer i treść są przekazywane operatorowi. Połączenia są inicjowane wyłącznie na jawne polecenie. Dokumentacja: https://www.twilio.com/docs/voice/api oraz https://www.twilio.com/docs/messaging/api/message-resource.

## Autostart i bezpieczeństwo

W menu ikony zasobnika można włączyć autostart Windows. Nie wykonujemy surowych poleceń powłoki z odpowiedzi modelu. Dane profilu i zadania pozostają w lokalnej bazie SQLite. Baza nie jest dodatkowo szyfrowana. Repozytorium zawiera kod i jest publiczne — sekrety trzymaj wyłącznie w Windows Credential Manager.

## Instalacja AI

1. Zainstaluj Ollama: https://ollama.com/download
2. W PowerShell wykonaj: `ollama pull gemma4:12b`
3. Uruchom GIEREKBOT.

## Budowanie

GitHub Actions uruchamia testy i buduje przenośny folder Windows. Artefakt pojawia się w Actions dopiero po udanym buildzie.
