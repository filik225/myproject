from django.urls import path

from . import views

urlpatterns = [
    path("tasks/", views.taskboard, name="taskboard"),
    path("api/tasks/", views.task_list, name="api_task_list"),
    path("api/tasks/<int:pk>/", views.task_detail, name="api_task_detail"),
]
