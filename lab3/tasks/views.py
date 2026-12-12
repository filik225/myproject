import json

from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import ensure_csrf_cookie

from .models import Task


# ---------- pomocnicze ----------

def error_response(message, status, errors=None):
    """Jednolity format błędu: {"error": "...", "errors": {...}}."""
    payload = {"error": message}
    if errors:
        payload["errors"] = errors
    return JsonResponse(payload, status=status)


def method_not_allowed(allowed):
    response = error_response("Niedozwolona metoda HTTP.", 405)
    response["Allow"] = ", ".join(allowed)
    return response


def parse_json_body(request):
    """Zwraca (dane, None) albo (None, odpowiedź z błędem 400)."""
    try:
        data = json.loads(request.body or b"")
    except (json.JSONDecodeError, UnicodeDecodeError):
        return None, error_response("Niepoprawny format JSON.", 400)
    if not isinstance(data, dict):
        return None, error_response("Oczekiwano obiektu JSON.", 400)
    return data, None


def clean_title(value):
    """Zwraca (tytuł, None) albo (None, komunikat błędu)."""
    if not isinstance(value, str):
        return None, "Treść zadania musi być tekstem."
    title = value.strip()
    if not title:
        return None, "Treść zadania nie może być pusta."
    if len(title) > Task.TITLE_MAX_LENGTH:
        return None, f"Treść zadania może mieć najwyżej {Task.TITLE_MAX_LENGTH} znaków."
    return title, None


# ---------- strona ----------

@ensure_csrf_cookie
def taskboard(request):
    """Strona TaskBoard - dane dociąga JavaScript z /api/tasks/."""
    return render(request, "tasks/taskboard.html")


# ---------- API ----------

def task_list(request):
    """GET - lista zadań, POST - nowe zadanie."""
    if request.method == "GET":
        tasks = [task.to_dict() for task in Task.objects.all()]
        return JsonResponse(tasks, safe=False)

    if request.method == "POST":
        data, error = parse_json_body(request)
        if error:
            return error

        title, message = clean_title(data.get("title"))
        if message:
            return error_response(message, 400, {"title": message})

        task = Task.objects.create(title=title)
        return JsonResponse(task.to_dict(), status=201)

    return method_not_allowed(["GET", "POST"])


def task_detail(request, pk):
    """PATCH - zmiana statusu (opcjonalnie treści), DELETE - usunięcie."""
    if request.method not in ("PATCH", "DELETE"):
        return method_not_allowed(["PATCH", "DELETE"])

    try:
        task = Task.objects.get(pk=pk)
    except Task.DoesNotExist:
        return error_response(f"Zadanie o ID {pk} nie istnieje.", 404)

    if request.method == "DELETE":
        task.delete()
        return JsonResponse({"deleted": pk})

    # PATCH
    data, error = parse_json_body(request)
    if error:
        return error

    if "completed" not in data and "title" not in data:
        return error_response("Brak pól do zmiany (completed lub title).", 400)

    if "completed" in data:
        if not isinstance(data["completed"], bool):
            message = "Pole completed musi mieć wartość true albo false."
            return error_response(message, 400, {"completed": message})
        task.completed = data["completed"]

    if "title" in data:
        title, message = clean_title(data["title"])
        if message:
            return error_response(message, 400, {"title": message})
        task.title = title

    task.save()
    return JsonResponse(task.to_dict())
