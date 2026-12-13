# Moje hobby – Laboratorium 7 (bezpieczeństwo: XSS, CSRF, CORS)

Folder `lab5` to piąty etap projektu w repozytorium, realizujący **Laboratorium 7: Bezpieczeństwo aplikacji Django**.
Kod jest kopią `lab4` (galeria technologii, `/api/items/`, TaskBoard). Modele i widoki zostały te same,
doszły zabezpieczenia, endpoint testowy CORS i testy bezpieczeństwa.

## Uruchomienie
```
cd lab5
pip install -r requirements.txt        # zawiera django-cors-headers
python manage.py migrate
python manage.py loaddata technologie zadania
python manage.py runserver             # http://127.0.0.1:8000
```
Testy: `python manage.py test` (60 testów, w tym 28 w `hobby/tests_security.py`).

Test CORS z innego originu (drugi terminal):
```
cd lab5/cors-frontend
python -m http.server 5500 --bind 127.0.0.1    # dozwolony origin
python -m http.server 5501 --bind 127.0.0.1    # niedozwolony origin
```
i otwórz http://127.0.0.1:5500/test-cors.html oraz http://127.0.0.1:5501/test-cors.html.

## Co się zmieniło względem lab4

| Plik | Zmiana |
|---|---|
| `lab0/settings.py` | `corsheaders` w `INSTALLED_APPS`, `CorsMiddleware` na początku `MIDDLEWARE`, `CORS_ALLOWED_ORIGINS`, `CORS_URLS_REGEX`, ustawienia ciasteczek sesji i CSRF, `CSRF_FAILURE_VIEW`, `SECRET_KEY` ze zmiennej środowiskowej |
| `hobby/views.py` | widok `cors_test` (GET, tylko odczyt) i `csrf_failure` (403 jako JSON dla `/api/`) |
| `hobby/urls.py` | `api/cors-test/` |
| `hobby/tests_security.py` | testy XSS, CSRF, CORS i ciasteczek |
| `cors-frontend/test-cors.html` | strona testowa uruchamiana z innego originu |
| `requirements.txt` | `django-cors-headers==4.9.0` |

## Zadanie 1 – XSS

- Szablony używają domyślnego autoescape (`{{ technology.name }}`), bez `|safe` i bez `{% autoescape off %}`.
- JavaScript (`taskboard.js`, `items.js`) wstawia dane z API przez `createElement` + `textContent`, nigdy przez `innerHTML`.
- Test: zadanie i technologia o nazwie `<script>alert('XSS')</script>` są wyświetlane jako tekst, okno `alert` się nie pojawia.
  W HTML z serwera jest `&lt;script&gt;…`, a w DOM listy nie ma żadnego elementu `<script>`.
- Testy automatyczne sprawdzają też pliki: brak `|safe` w szablonach i brak `innerHTML`, `outerHTML`,
  `insertAdjacentHTML`, `document.write` w plikach JS.

## Zadanie 2 – CSRF

- `django.middleware.csrf.CsrfViewMiddleware` jest w `MIDDLEWARE`, żaden widok nie ma `@csrf_exempt`.
- Formularz TaskBoard ma `{% csrf_token %}`, a `fetch()` wysyła token w nagłówku `X-CSRFToken`.
- Gdy kontrola CSRF się nie uda, `/api/...` dostaje JSON `{"error": "Brak albo niepoprawny token CSRF."}` z kodem 403,
  więc strona pokazuje czytelny komunikat. Zwykłe strony dostają standardową stronę błędu Django.

| Żądanie `POST /api/tasks/` | Status | Wynik |
|---|---|---|
| z poprawnym tokenem w `X-CSRFToken` | **201 Created** | zadanie zapisane |
| bez nagłówka `X-CSRFToken` | **403 Forbidden** | `CSRF token missing`, nic nie zapisano |
| z błędnym tokenem | **403 Forbidden** | token odrzucony, nic nie zapisano |

Różnica: middleware porównuje token z nagłówka z tokenem z ciasteczka `csrftoken`. Strona z innej domeny
nie zna tej wartości, więc nie podrobi żądania, nawet jeśli przeglądarka dołączy ciasteczko.

## Zadanie 3 – SOP i CORS

Endpoint `GET /api/cors-test/` zwraca `{"message": "Odpowiedz z Django", "status": "ok"}` i nie zmienia danych.

```python
CORS_ALLOWED_ORIGINS = os.environ.get('DJANGO_CORS_ORIGINS', 'http://127.0.0.1:5500').split()
CORS_URLS_REGEX = r'^/api/.*$'
CORS_ALLOW_CREDENTIALS = False
```

| Test | Wynik |
|---|---|
| origin `:5500` przed konfiguracją / po usunięciu z listy (`DJANGO_CORS_ORIGINS=""`) | serwer odpowiada 200, ale bez `Access-Control-Allow-Origin`; przeglądarka blokuje odczyt, w konsoli błąd *blocked by CORS policy* |
| origin `:5500` po konfiguracji | nagłówek `Access-Control-Allow-Origin: http://127.0.0.1:5500`, skrypt odczytuje JSON |
| origin `:5501` (nie ma go na liście) | brak nagłówka, `TypeError: Failed to fetch` |
| `POST /api/tasks/` z `:5500` | preflight `OPTIONS` przechodzi (200), ale sam POST dostaje **403** z kontroli CSRF |

Wniosek: CORS decyduje tylko o tym, czy skrypt z innego originu może **odczytać** odpowiedź.
Nie jest logowaniem ani autoryzacją i nie zastępuje CSRF ani walidacji danych.

**Pytanie kontrolne – dlaczego dodanie frontendu do `CORS_ALLOWED_ORIGINS` nie oznacza, że każdy jego użytkownik może modyfikować dane?**
Wpis na liście CORS dotyczy aplikacji (originu), a nie osoby. Mówi przeglądarce tylko tyle, że skrypt z tego adresu może czytać odpowiedzi.
O tym, czy konkretny użytkownik może coś zmienić, decyduje serwer przy każdym żądaniu: uwierzytelnienie (sesja, token),
uprawnienia, token CSRF i walidacja danych. Poza tym CORS egzekwuje tylko przeglądarka. Ktoś, kto użyje `curl` albo własnego skryptu,
w ogóle go nie ma, więc zabezpieczenia muszą być po stronie serwera. W tym projekcie POST z dozwolonego originu i tak dostaje 403.

## Zadanie 4 – ciasteczka

```python
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SECURE = not DEBUG
SESSION_COOKIE_SAMESITE = 'Lax'
CSRF_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SAMESITE = 'Lax'
```

- **HttpOnly** – JavaScript nie odczyta `sessionid` (`document.cookie` go nie pokazuje), więc nawet udany XSS nie ukradnie sesji.
- **SameSite=Lax** – przeglądarka wysyła ciasteczko przy żądaniach z tej samej strony i przy zwykłym przejściu z innej strony
  linkiem (GET, nawigacja najwyższego poziomu). Nie wysyła go przy POST z formularza innej strony, przy `fetch`, `iframe` ani obrazkach z innej domeny.
  To dodatkowa warstwa, a nie zamiennik tokenu CSRF (np. starsze przeglądarki, żądania GET zmieniające dane, subdomeny).
- **Secure** – ciasteczko idzie tylko po HTTPS. Lokalnie aplikacja działa na `http://127.0.0.1:8000`, więc `Secure=True`
  zablokowałoby logowanie do `/admin/`. Dlatego wartość zależy od środowiska: na PythonAnywhere (`DJANGO_DEBUG=0`, HTTPS) jest włączone,
  lokalnie (DEBUG) wyłączone.

## Zadanie dodatkowe – sessionid a JWT

- Przeglądarka trzyma identyfikator sesji w ciasteczku `sessionid` (DevTools → Application → Cookies).
- Django trzyma dane sesji w bazie, w tabeli `django_session` (`session_key`, `session_data`, `expire_date`).
  `SessionMiddleware` odczytuje `sessionid` z żądania, szuka wiersza o tym `session_key` i ładuje dane do `request.session`.
- JWT ma budowę `HEADER.PAYLOAD.SIGNATURE`: trzy części zakodowane Base64URL i rozdzielone kropkami.
- Base64URL to kodowanie, a nie szyfrowanie. Każdy może zdekodować payload i go przeczytać.
  Podpis tylko potwierdza, że nikt go nie zmienił, dlatego w payloadzie nie umieszcza się haseł ani sekretów.
- Różnica praktyczna: sesję Django można od razu unieważnić po stronie serwera (wylogowanie usuwa wiersz z `django_session`).
  JWT jest ważny aż do upływu `exp`, bo serwer nie trzyma jego stanu. Unieważnienie wymaga czarnej listy albo krótkiego czasu życia tokenu.

## Testy końcowe

| # | Test | Warunki | Wynik | HTTP |
|---|---|---|---|---|
| 1 | Ciąg XSS nie jest wykonywany | TaskBoard i galeria, nazwa `<script>alert('XSS')</script>` | tekst widoczny, brak okna `alert` | 201 / 200 |
| 2 | Dane w DOM przez `textContent` | konsola: `#task-list script` → 0, węzeł `#text` | brak elementu `<script>` w DOM | – |
| 3 | POST z tokenem CSRF | formularz TaskBoard, nagłówek `X-CSRFToken` | zadanie zapisane | 201 |
| 4 | POST bez tokenu / ze złym tokenem | `fetch` z konsoli | odrzucone, nic nie zapisano | 403 |
| 5 | Dozwolony origin | `:5500` → `/api/cors-test/` | `Access-Control-Allow-Origin`, JSON odczytany | 200 |
| 6 | Niedozwolony origin | `:5501` → `/api/cors-test/` | brak nagłówka, `Failed to fetch` | 200 (zablokowane przez przeglądarkę) |
| 7 | POST z dozwolonego originu | `:5500` → `POST /api/tasks/` | preflight OK, CSRF odrzuca | 200 / 403 |
| 8 | Ciasteczka | logowanie do `/admin/` | `sessionid`: HttpOnly, SameSite=Lax; Secure na HTTPS | 302 |

## Zrzuty ekranu (`screenshots/`)

| Plik | Co pokazuje |
|---|---|
| `01-xss-taskboard.png` | zadanie `<script>alert('XSS')</script>` wyświetlone jako tekst |
| `02-xss-galeria.png`, `03-xss-api-fetch.png` | ta sama treść w szablonie Django i w kartach z `fetch()` |
| `04-xss-konsola.png` | konsola: 0 elementów `<script>` w liście, tytuł to węzeł `#text` |
| `05-csrf-201-naglowki.png` | Network: POST z `X-CSRFToken` → 201 Created |
| `06-csrf-403-konsola.png`, `07-csrf-403-network.png` | POST bez tokenu i ze złym tokenem → 403 |
| `08-cors-przed-konsola.png`, `09-cors-przed-network.png` | origin `:5500` bez konfiguracji CORS – odczyt zablokowany |
| `10-cors-dozwolony-naglowki.png`, `11-cors-dozwolony-konsola.png` | `:5500` po konfiguracji – `Access-Control-Allow-Origin` |
| `12-cors-niedozwolony-konsola.png`, `13-cors-niedozwolony-network.png` | `:5501` – zablokowany |
| `14-cors-preflight-options.png`, `15-cors-post-403-csrf.png` | preflight OPTIONS przechodzi, POST odrzucony przez CSRF |
| `16-cookies-lokalnie.png` | Application → Cookies: `sessionid` HttpOnly, SameSite=Lax |
| `17-produkcja-post-201.png` | PythonAnywhere (HTTPS): POST z tokenem → 201 |
| `18-produkcja-csrf-403.png` | PythonAnywhere: POST bez tokenu → 403 |
| `19-produkcja-cookies.png` | PythonAnywhere: `csrftoken` z flagami Secure i SameSite=Lax |

## Publikacja

https://26npifdaszewski.pythonanywhere.com/ – aplikacja działa po HTTPS, plik WSGI ustawia `DJANGO_DEBUG=0`
(ciasteczka z flagą Secure) i `DJANGO_SECRET_KEY` (klucz poza repozytorium).
