from datetime import date

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Technology


class TechnologyViewsTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.django = Technology.objects.create(
            name="Django", category="WEB", description="Framework webowy.",
            skill_level=3, started_on=date(2026, 10, 1), currently_learning=True,
        )
        cls.python = Technology.objects.create(
            name="Python", category="CODE", description="Język programowania.",
            skill_level=4, started_on=date(2024, 9, 1), currently_learning=False,
        )

    def test_str(self):
        self.assertEqual(str(self.django), "Django (Strony internetowe)")

    def test_gallery_lists_records_from_db(self):
        response = self.client.get(reverse("gallery"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Django")
        self.assertContains(response, "Python")
        self.assertContains(response, reverse("gallery_detail", args=[self.django.pk]))
        self.assertEqual(response.context["total_count"], 2)
        # sortowanie: najpierw "aktualnie się uczę"
        self.assertEqual(list(response.context["technologies"]), [self.django, self.python])

    def test_detail_page(self):
        response = self.client.get(reverse("gallery_detail", args=[self.python.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Język programowania.")
        self.assertContains(response, "opanowane")

    def test_detail_missing_returns_404(self):
        response = self.client.get("/gallery/99999/")
        self.assertEqual(response.status_code, 404)

    def test_lab1_pages_still_work(self):
        for name in ("home", "about"):
            self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_admin_changelist(self):
        User.objects.create_superuser("admin", "a@example.com", "test-pass-123")
        self.client.login(username="admin", password="test-pass-123")
        response = self.client.get("/admin/hobby/technology/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Django")
