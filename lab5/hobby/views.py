from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from django.views.csrf import csrf_failure as default_csrf_failure

from .models import Technology


def home(request):
    context = {
        "hobby_name": "Programowanie",
        "description": "Lubię tworzyć aplikacje i poznawać nowe technologie.",
    }
    return render(request, "hobby/home.html", context)


def about(request):
    context = {
        "hobby_name": "Programowanie",
    }
    return render(request, "hobby/about.html", context)


def gallery(request):
    # ORM: najpierw technologie, których aktualnie się uczę, potem alfabetycznie
    technologies = Technology.objects.order_by("-currently_learning", "name")

    context = {
        "technologies": technologies,
        "total_count": Technology.objects.count(),
        "learning_count": Technology.objects.filter(currently_learning=True).count(),
        "categories": Technology.CATEGORY_CHOICES,
    }
    return render(request, "hobby/gallery.html", context)


def gallery_detail(request, pk):
    # pk przychodzi z adresu /gallery/<pk>/; brak rekordu -> 404 Not Found
    technology = get_object_or_404(Technology, pk=pk)
    return render(request, "hobby/gallery_detail.html", {"technology": technology})


BOOL_VALUES = {"true": True, "1": True, "false": False, "0": False}

# ensure_ascii=False - polskie znaki czytelne w przeglądarce, indent - czytelny podgląd
JSON_PARAMS = {"ensure_ascii": False, "indent": 2}


def technology_to_dict(technology):
    """Rekord z bazy -> słownik z typami zgodnymi z JSON."""
    return {
        "id": technology.id,                                   # liczba
        "name": technology.name,                               # tekst
        "category": technology.category,                       # kod, np. "WEB"
        "category_label": technology.get_category_display(),   # nazwa kategorii
        "symbol": technology.symbol,
        "description": technology.description,
        "skill_level": technology.skill_level,                 # liczba 1-5
        "started_on": technology.started_on.isoformat(),       # data "RRRR-MM-DD"
        "currently_learning": technology.currently_learning,   # true / false
        "docs_url": technology.docs_url,
        "detail_url": reverse("gallery_detail", args=[technology.pk]),
    }


def api_error(message, status):
    return JsonResponse({"error": message}, status=status, json_dumps_params=JSON_PARAMS)


def api_items(request):
    """GET /api/items/ - technologie z bazy jako JSON.

    Filtry (parametry URL, filtrowanie przez ORM):
      ?learning=true|false   - czy aktualnie się uczę
      ?category=WEB          - kod kategorii
      ?min_level=3           - minimalny poziom znajomości (1-5)
    """
    if request.method != "GET":
        response = api_error("Niedozwolona metoda HTTP. Użyj GET.", 405)
        response["Allow"] = "GET"
        return response

    technologies = Technology.objects.all()
    filters = {}

    learning = request.GET.get("learning", "").strip().lower()
    if learning:
        if learning not in BOOL_VALUES:
            return api_error("Parametr learning musi mieć wartość true albo false.", 400)
        technologies = technologies.filter(currently_learning=BOOL_VALUES[learning])
        filters["learning"] = BOOL_VALUES[learning]

    category = request.GET.get("category", "").strip().upper()
    if category:
        valid = dict(Technology.CATEGORY_CHOICES)
        if category not in valid:
            return api_error(
                f"Nieznana kategoria. Dozwolone: {', '.join(valid)}.", 400
            )
        technologies = technologies.filter(category=category)
        filters["category"] = category

    min_level = request.GET.get("min_level", "").strip()
    if min_level:
        if not min_level.isdigit() or not 1 <= int(min_level) <= 5:
            return api_error("Parametr min_level musi być liczbą od 1 do 5.", 400)
        technologies = technologies.filter(skill_level__gte=int(min_level))
        filters["min_level"] = int(min_level)

    technologies = technologies.order_by("-currently_learning", "name")
    items = [technology_to_dict(t) for t in technologies]

    return JsonResponse(
        {"count": len(items), "filters": filters, "items": items},
        json_dumps_params=JSON_PARAMS,
    )


def cors_test(request):
    """GET /api/cors-test/ - endpoint tylko do odczytu, do sprawdzania CORS."""
    if request.method != "GET":
        response = api_error("Niedozwolona metoda HTTP. Użyj GET.", 405)
        response["Allow"] = "GET"
        return response
    return JsonResponse({"message": "Odpowiedz z Django", "status": "ok"})


def csrf_failure(request, reason=""):
    """Odpowiedź 403, gdy żądanie nie przeszło kontroli CSRF.

    Dla API zwraca JSON, żeby JavaScript mógł pokazać czytelny komunikat.
    Dla zwykłych stron zostaje standardowa strona błędu Django.
    """
    if request.path.startswith("/api/"):
        return JsonResponse(
            {"error": "Brak albo niepoprawny token CSRF.", "reason": reason},
            status=403,
            json_dumps_params=JSON_PARAMS,
        )
    return default_csrf_failure(request, reason=reason)
