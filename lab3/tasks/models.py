from django.db import models


class Task(models.Model):
    """Pojedyncze zadanie na liście TaskBoard."""

    TITLE_MAX_LENGTH = 200

    # treść zadania - krótki tekst
    title = models.CharField("treść zadania", max_length=TITLE_MAX_LENGTH)

    # status logiczny: ukończone / aktywne
    completed = models.BooleanField("ukończone", default=False)

    # data i czas utworzenia - ustawiane automatycznie przy zapisie
    created_at = models.DateTimeField("utworzono", auto_now_add=True)

    class Meta:
        verbose_name = "zadanie"
        verbose_name_plural = "zadania"
        ordering = ["-created_at", "-id"]

    def __str__(self):
        return self.title

    def to_dict(self):
        """Słownik gotowy do wysłania jako JSON."""
        return {
            "id": self.id,
            "title": self.title,
            "completed": self.completed,
            "created_at": self.created_at.isoformat(),
        }
