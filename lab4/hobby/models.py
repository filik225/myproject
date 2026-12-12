from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class Technology(models.Model):
    """Technologia / obszar programowania, który poznaję w ramach hobby."""

    CATEGORY_CHOICES = [
        ("WEB", "Strony internetowe"),
        ("CODE", "Programowanie"),
        ("SYSTEMS", "Systemy i infrastruktura"),
        ("DESIGN", "Wygląd i UX"),
        ("DATA", "Bazy danych"),
        ("OTHER", "Inne"),
    ]

    # krótki tekst -> CharField (nazwa ma kilka-kilkanaście znaków)
    name = models.CharField("nazwa", max_length=100)

    # krótki tekst z ograniczoną listą wartości -> CharField + choices
    category = models.CharField(
        "kategoria", max_length=10, choices=CATEGORY_CHOICES, default="CODE"
    )

    # bardzo krótki tekst - symbol wyświetlany na karcie, np. </> albo { }
    symbol = models.CharField("symbol", max_length=5, default="</>")

    # dłuższy tekst bez limitu długości -> TextField
    description = models.TextField("opis")

    # liczba całkowita w skali 1-5 -> PositiveSmallIntegerField + walidatory
    skill_level = models.PositiveSmallIntegerField(
        "poziom znajomości (1-5)",
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )

    # data -> DateField (bez godziny, bo liczy się tylko dzień)
    started_on = models.DateField("rozpoczęcie nauki")

    # tak / nie -> BooleanField
    currently_learning = models.BooleanField("aktualnie się uczę", default=True)

    # pole dobrane do tematu: link do dokumentacji -> URLField (walidacja adresu)
    docs_url = models.URLField("dokumentacja", blank=True)

    class Meta:
        verbose_name = "technologia"
        verbose_name_plural = "technologie"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.get_category_display()})"
