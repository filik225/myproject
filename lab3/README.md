# Moje hobby – LAB 3 (JavaScript w aplikacji Django: TaskBoard)

Rozbudowa projektu z laboratorium 2. Doszła aplikacja `tasks` – **TaskBoard**, lista zadań
zapisana w bazie Django, obsługiwana z przeglądarki przez `fetch()` i JSON, bez przeładowywania strony.

## Model `Task` (aplikacja `tasks`)

| Pole | Typ | Opis |
|---|---|---|
| `title` | `CharField(200)` | treść zadania |
| `completed` | `BooleanField` (domyślnie `False`) | status: ukończone / aktywne |
| `created_at` | `DateTimeField(auto_now_add=True)` | data i czas utworzenia |

Zadania są sortowane od najnowszych. Model jest też dostępny w panelu `/admin/`.

## API (JSON)

| Endpoint | Działanie | Kody |
|---|---|---|
| `GET /api/tasks/` | lista zadań | 200 |
| `POST /api/tasks/` | nowe zadanie, body `{"title": "..."}` | 201, 400 |
| `PATCH /api/tasks/<id>/` | zmiana statusu, body `{"completed": true}` (opcjonalnie też `title`) | 200, 400, 404 |
| `DELETE /api/tasks/<id>/` | usunięcie zadania | 200, 404 |

Błędy zwracane są zawsze jako JSON: `{"error": "czytelny komunikat"}`.
- pusty / sam-spacjowy / za długi `title`, `completed` inny niż `true`/`false`, zepsuty JSON → **400**
- nieistniejące ID → **404**
- niedozwolona metoda (np. `PUT`) → **405**
- żądanie modyfikujące bez tokenu CSRF → **403**

**CSRF:** ochrona Django jest włączona (bez `csrf_exempt`). Szablon zawiera `{% csrf_token %}`,
a JavaScript wysyła token w nagłówku `X-CSRFToken` przy każdym `POST`, `PATCH` i `DELETE`.

## Frontend

- szablon: `tasks/templates/tasks/taskboard.html` (dziedziczy wygląd z `hobby/base.html`)
- JavaScript: `tasks/static/tasks/taskboard.js`
- style: `tasks/static/tasks/taskboard.css`

Podział kodu JavaScript na funkcje:

| Funkcja | Rola |
|---|---|
| `apiRequest()` | wspólne `fetch()`: nagłówki, CSRF, sprawdzanie `response.ok`, komunikat błędu z JSON |
| `loadTasks()` | pobranie listy po załadowaniu strony |
| `renderTasks()`, `createTaskElement()` | budowanie listy w DOM (treść użytkownika tylko przez `textContent`) |
| `getFilteredTasks()`, `setFilter()` | filtry: wszystkie / aktywne / ukończone (`Array.filter`) |
| `updateSummary()` | liczniki: wszystkie, aktywne, ukończone |
| `addTask()` | walidacja i `POST`, po sukcesie odświeżenie widoku i wyczyszczenie formularza |
| `toggleTask()` | `PATCH` – zmiana statusu |
| `deleteTask()` | `DELETE` – usunięcie |
| `showMessage()` | komunikaty: błąd, ostrzeżenie walidacyjne, sukces |

Wszystkie zdarzenia są podpinane przez `addEventListener()`. Zadania ukończone są przekreślone,
mają zieloną krawędź i zaznaczony checkbox.

## Podstrony
- `/` – strona główna
- `/about/` – informacje o hobby
- `/gallery/`, `/gallery/<id>/` – technologie z bazy (LAB 2)
- `/tasks/` – **TaskBoard (LAB 3)**
- `/api/tasks/`, `/api/tasks/<id>/` – API
- `/admin/` – panel administracyjny

## Uruchomienie
```
cd lab3
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```
Następnie otwórz http://127.0.0.1:8000/tasks/

Baza `db.sqlite3` zawiera przykładowe zadania. Na pustej bazie można je wczytać poleceniem:
```
python manage.py loaddata zadania
```

Testy: `python manage.py test` (API, walidacja, 404, 405, CSRF oraz testy z LAB 2).

## Prezentacja – scenariusz
1. **Pobranie listy z API** – wejdź na `/tasks/`; w narzędziach deweloperskich (F12 → Sieć) widać `GET /api/tasks/`.
2. **Dodanie zadania** – wpisz treść i kliknij „Dodaj zadanie”; pole się czyści, liczniki rosną.
3. **Zmiana statusu i usunięcie** – „Ukończ” / „Przywróć” (albo checkbox) oraz „Usuń”. Po odświeżeniu strony (F5) zmiany zostają – są w bazie.
4. **Filtry i liczniki** – przyciski „Wszystkie / Aktywne / Ukończone”.
5. **Komunikaty** – kliknij „Dodaj zadanie” z pustym polem (albo samymi spacjami) → ostrzeżenie.
   Błąd API: zatrzymaj serwer (Ctrl+C) i kliknij dowolną akcję → „Brak połączenia z serwerem”.
   Błąd z backendu (np. 404) można pokazać, usuwając zadanie w drugiej karcie i klikając „Usuń” w pierwszej.
