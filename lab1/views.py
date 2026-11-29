
from django.shortcuts import render


def home(request):
    context = {
        "hobby_name": "Programowanie",
        "description": "Lubię tworzyć aplikacje i poznawać nowe technologie.",
    }
    return render(request, "lab1/home.html", context)


def about(request):
    context = {
        "hobby_name": "Programowanie",
    }
    return render(request, "lab1/about.html", context)


def gallery(request):
    return render(request, "lab1/gallery.html")
