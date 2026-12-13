from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("gallery/", views.gallery, name="gallery"),
    path("gallery/<int:pk>/", views.gallery_detail, name="gallery_detail"),
    path("api/items/", views.api_items, name="api_items"),
    path("api/cors-test/", views.cors_test, name="cors_test"),
]
