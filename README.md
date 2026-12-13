# Programowanie internetowe – laboratoria Django

Projekt **Moje hobby** (programowanie), rozwijany na kolejnych laboratoriach.
Każde laboratorium to osobny, kompletny projekt Django we własnym folderze.

| Folder | Laboratorium | Zakres |
|---|---|---|
| [`lab1/`](lab1/) | LAB 1 | URL → View → Template → HTML + CSS, dane w kodzie |
| [`lab2/`](lab2/) | LAB 2 | Model `Technology`, migracje, Django Admin, ORM, strona szczegółów, 404 |
| [`lab3/`](lab3/) | LAB 3 | TaskBoard: model `Task`, API JSON (GET/POST/PATCH/DELETE), `fetch()`, DOM, filtry, CSRF |
| [`lab4/`](lab4/) | LAB 4 | `/api/items/` (JSON z ORM, filtry w URL), sekcja „Wczytaj dane” w galerii, `fetch()` + DOM |
| [`lab5/`](lab5/) | Laboratorium 7 | Bezpieczeństwo: XSS, CSRF, SOP/CORS (`django-cors-headers`, `/api/cors-test/`), ciasteczka sesji |

## Uruchomienie wybranego laboratorium
```
cd lab5            # albo lab1, lab2, lab3, lab4
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Szczegóły każdego laboratorium są w pliku `README.md` w jego folderze.
