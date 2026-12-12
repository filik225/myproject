from django.contrib import admin

from .models import Technology


@admin.register(Technology)
class TechnologyAdmin(admin.ModelAdmin):
    list_display = ("name", "category", "skill_level", "started_on", "currently_learning")
    list_filter = ("category", "currently_learning")
    search_fields = ("name", "description")
