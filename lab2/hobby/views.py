from django.shortcuts import get_object_or_404, render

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
    }
    return render(request, "hobby/gallery.html", context)


def gallery_detail(request, pk):
    # pk przychodzi z adresu /gallery/<pk>/; brak rekordu -> 404 Not Found
    technology = get_object_or_404(Technology, pk=pk)
    return render(request, "hobby/gallery_detail.html", {"technology": technology})
