# Programowanie internetowe – laboratoria Django

Projekt **Moje hobby** (programowanie), rozwijany na kolejnych laboratoriach.
Każde laboratorium to osobny, kompletny projekt Django we własnym folderze.

| Folder | Laboratorium | Zakres |
|---|---|---|
| [`lab1/`](lab1/) | LAB 1 | URL → View → Template → HTML + CSS, dane w kodzie |
| [`lab2/`](lab2/) | LAB 2 | Model `Technology`, migracje, Django Admin, ORM, strona szczegółów, 404 |
| [`lab3/`](lab3/) | LAB 3 | TaskBoard: model `Task`, API JSON (GET/POST/PATCH/DELETE), `fetch()`, DOM, filtry, CSRF |

## Uruchomienie wybranego laboratorium
```
cd lab3            # albo lab1, lab2
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Szczegóły każdego laboratorium są w pliku `README.md` w jego folderze.
