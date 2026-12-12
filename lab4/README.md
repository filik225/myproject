# Moje hobby – LAB 4 (Django API + JavaScript `fetch()`)

Rozbudowa projektu z laboratorium 3. Na stronie **/gallery/** jest nowa sekcja
„Technologie pobierane przez fetch()”. Po kliknięciu **Wczytaj dane** JavaScript pobiera rekordy
modelu `Technology` (z LAB 2) z endpointu `/api/items/` i buduje z nich karty w DOM, bez przeładowania strony.
TaskBoard z LAB 3 (`/tasks/`) działa bez zmian.

## Uruchomienie
```
cd lab4
pip install -r requirements.txt
python manage.py migrate
python manage.py loaddata technologie zadania   # przykładowe dane
python manage.py runserver
```
Baza `db.sqlite3` nie jest w repozytorium (`.gitignore`). `migrate` tworzy pustą bazę, a `loaddata` wczytuje
6 technologii i 4 przykładowe zadania. Konto do `/admin/`: `python manage.py createsuperuser`.

- strona z sekcją API: http://127.0.0.1:8000/gallery/#api
- endpoint: http://127.0.0.1:8000/api/items/

Testy: `python manage.py test` (32 testy, w tym 9 dla `/api/items/`).

## Endpoint `GET /api/items/`

Widok `api_items` w `hobby/views.py` pobiera rekordy **przez ORM** (`Technology.objects...`),
zamienia każdy na słownik (`technology_to_dict`) i zwraca go przez `JsonResponse`.

```json
{
  "count": 6,
  "filters": {},
  "items": [
    {
      "id": 1,
      "name": "Django",
      "category": "WEB",
      "category_label": "Strony internetowe",
      "symbol": "</>",
      "description": "Framework w Pythonie…",
      "skill_level": 3,
      "started_on": "2026-10-01",
      "currently_learning": true,
      "docs_url": "https://docs.djangoproject.com/",
      "detail_url": "/gallery/1/"
    }
  ]
}
```

Typy: `id` i `skill_level` – liczby, `currently_learning` – `true`/`false`, `started_on` – data ISO jako tekst.
Pusta baza → `{"count": 0, "filters": {}, "items": []}` z kodem 200.

### Filtry (parametry URL → ORM)

| Parametr | Przykład | Zapytanie ORM |
|---|---|---|
| `learning` | `?learning=true` | `.filter(currently_learning=True)` |
| `category` | `?category=WEB` | `.filter(category="WEB")` |
| `min_level` | `?min_level=4` | `.filter(skill_level__gte=4)` |

Filtry można łączyć: `/api/items/?learning=false&min_level=4`.
Błędna wartość (np. `?category=XYZ`, `?min_level=9`) → **400** i `{"error": "…"}`. Metoda inna niż GET → **405**.

## Frontend

| Plik | Co zawiera |
|---|---|
| `hobby/templates/hobby/gallery.html` | sekcja `#api`: nagłówek, filtry, przycisk „Wczytaj dane”, komunikat ładowania, obszar wyników |
| `hobby/static/hobby/items.js` | `fetch()`, kontrola `response.ok`, `response.json()`, budowanie DOM |
| `hobby/static/hobby/style.css` | style w części „LAB 4”, spójne z resztą strony (te same karty i tagi co w galerii) |

Funkcje w `items.js`:
- `buildApiUrl()` – składa adres z wybranych filtrów (`URLSearchParams`),
- `loadItems()` – pokazuje komunikat ładowania, wysyła `fetch()`, sprawdza `response.ok`, parsuje JSON; w `finally` chowa komunikat ładowania,
- `renderItems()` / `createItemCard()` – tworzą elementy przez `createElement` i `textContent` (bez `innerHTML`),
- `showMessage()` – komunikaty: błąd połączenia, błąd HTTP (z treścią z JSON-a), brak rekordów.

Po pierwszym wczytaniu zmiana filtra od razu pobiera dane ponownie.

## Zrzuty ekranu

**Strona po pobraniu danych**
![Strona po pobraniu danych](screenshots/1-strona-po-pobraniu.png)

**Endpoint z odpowiedzią JSON** (`/api/items/`)
![Endpoint JSON](screenshots/2-endpoint-json.png)

**Działanie filtra** – w interfejsie (`learning=false&min_level=4`) i w samym endpoincie (`?learning=false`)
![Filtr w interfejsie](screenshots/3-filtr.png)
![Filtr w endpoincie](screenshots/4-endpoint-filtr.png)

**Pusta lista i błąd połączenia**
![Pusta lista](screenshots/5-pusta-lista.png)
![Błąd połączenia](screenshots/6-blad-polaczenia.png)

## Jak dane trafiają z bazy do DOM

1. Użytkownik klika **Wczytaj dane** – zdarzenie `submit` formularza, `preventDefault()` blokuje przeładowanie.
2. `buildApiUrl()` tworzy adres, np. `/api/items/?learning=true`.
3. `fetch()` wysyła żądanie HTTP GET w tle.
4. Django: `urls.py` → widok `api_items` → odczyt `request.GET` → `Technology.objects.filter(...)` → SQL do SQLite.
5. Rekordy zamieniane są na słowniki i wysyłane przez `JsonResponse` (nagłówek `Content-Type: application/json`).
6. JavaScript sprawdza `response.ok`, a `response.json()` zamienia tekst JSON na obiekt.
7. `renderItems()` tworzy karty i wstawia je do `#api-results` – zmienia się tylko ta część strony.

## Jak pokazać obsługę błędów
- **Brak rekordów:** filtr „Opanowane” + poziom „5/5”.
- **Błąd HTTP:** w konsoli przeglądarki (F12) wpisz `loadItems('/api/items/?category=XYZ')` → „Serwer zwrócił błąd: HTTP 400 – Nieznana kategoria…”.
- **Błąd połączenia:** zatrzymaj serwer (Ctrl+C) i kliknij „Wczytaj dane”.

## Pytania kontrolne

**Czym różni się odpowiedź HTML od JSON? / endpoint JSON od widoku z template?**
Widok z template (`render`) zwraca gotową stronę HTML (`text/html`) – strukturę, treść i wygląd, do wyświetlenia przez przeglądarkę.
Endpoint JSON (`JsonResponse`) zwraca same dane (`application/json`) w formacie obiektów i tablic, bez wyglądu.
O tym, jak je pokazać, decyduje JavaScript.

**Co robi `fetch()`?**
Wysyła żądanie HTTP z poziomu JavaScriptu, w tle, bez przeładowania strony. Zwraca obietnicę (`Promise`) z obiektem `Response`.

**Dlaczego sprawdzamy `response.ok`?**
`fetch()` odrzuca obietnicę tylko przy błędzie sieci. Odpowiedzi 404, 400 czy 500 są dla niego „udane”.
`response.ok` jest `true` tylko dla kodów 200–299, więc bez tego sprawdzenia strona próbowałaby wyświetlić odpowiedź z błędem jak dane.

**Co zwraca `response.json()`?**
Obietnicę, która po odczytaniu treści odpowiedzi daje obiekt JavaScript (tu: `{count, filters, items}`). Gdy treść nie jest poprawnym JSON-em, obietnica jest odrzucana.

**Dlaczego aktualizacja DOM nie wymaga przeładowania strony?**
DOM to „żywy” model strony w przeglądarce. JavaScript dodaje, zmienia i usuwa jego elementy, a przeglądarka od razu je przerysowuje.
Nowa strona z serwera nie jest potrzebna, bo dane przyszły osobnym żądaniem `fetch()`.

**Gdzie powinno odbywać się filtrowanie danych?**
Po stronie serwera, w Django przez ORM (`filter()` → `WHERE` w SQL). Do przeglądarki trafiają tylko potrzebne rekordy,
baza robi to wydajnie, a logika jest w jednym miejscu i działa też dla innych klientów API.
