# Moje hobby – LAB 2 (Django: model, baza danych i ORM)

Rozbudowa projektu z laboratorium 1 (katalog główny repozytorium).
Strona `/gallery/` nie pokazuje już danych wpisanych na sztywno – pobiera je z bazy SQLite przez ORM Django.

## Temat projektu
Moje hobby to programowanie. Galeria prezentuje technologie, które poznaję.

## Model `Technology` (aplikacja `hobby`)

| Pole | Typ | Dlaczego |
|---|---|---|
| `name` | `CharField(100)` | krótka nazwa technologii |
| `category` | `CharField` + `choices` | jedna z kilku stałych kategorii (WEB, CODE, SYSTEMS…) |
| `symbol` | `CharField(5)` | krótki symbol na karcie, np. `</>` |
| `description` | `TextField` | dłuższy opis bez limitu znaków |
| `skill_level` | `PositiveSmallIntegerField` (1–5) | liczba w skali, z walidatorami min/max |
| `started_on` | `DateField` | data rozpoczęcia nauki (sam dzień, bez godziny) |
| `currently_learning` | `BooleanField` | tak/nie – czy aktualnie się uczę |
| `docs_url` | `URLField` | link do dokumentacji, Django sprawdza poprawność adresu |

`__str__` zwraca np. `Django (Strony internetowe)` – tak rekord wyświetla się w panelu admina.

## Podstrony
- `/` – strona główna
- `/about/` – informacje o hobby
- `/gallery/` – lista technologii z bazy (najpierw te w trakcie nauki, liczba rekordów)
- `/gallery/<id>/` – szczegóły jednej technologii (brak rekordu → 404)
- `/admin/` – panel administracyjny

## Uruchomienie
```
cd lab2
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Następnie otwórz http://127.0.0.1:8000/

Baza `db.sqlite3` zawiera przykładowe rekordy. Na pustej bazie można je wczytać poleceniem:
```
python manage.py loaddata technologie
```

Testy: `python manage.py test hobby`
