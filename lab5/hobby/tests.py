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


class ItemsApiTests(TestCase):
    """LAB 4: /api/items/ - JSON z bazy przez ORM + filtry z parametrów URL."""

    @classmethod
    def setUpTestData(cls):
        data = [
            ("Django", "WEB", 3, True),
            ("Python", "CODE", 4, False),
            ("HTML i CSS", "DESIGN", 4, False),
            ("SQL", "DATA", 2, True),
            ("Linux", "SYSTEMS", 2, True),
            ("Git", "OTHER", 5, True),
        ]
        for name, category, level, learning in data:
            Technology.objects.create(
                name=name, category=category, skill_level=level,
                currently_learning=learning, description=f"Opis {name}",
                started_on=date(2026, 1, 1),
            )
        cls.url = reverse("api_items")

    def get_json(self, query=""):
        response = self.client.get(self.url + query)
        self.assertEqual(response["Content-Type"], "application/json")
        return response, response.json()

    def test_returns_all_records_from_db(self):
        response, data = self.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data["count"], Technology.objects.count())
        self.assertEqual(len(data["items"]), 6)

    def test_fields_and_types(self):
        _, data = self.get_json()
        item = data["items"][0]
        self.assertIsInstance(item["id"], int)
        self.assertIsInstance(item["name"], str)
        self.assertIsInstance(item["skill_level"], int)
        self.assertIsInstance(item["currently_learning"], bool)
        self.assertRegex(item["started_on"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertEqual(item["detail_url"], reverse("gallery_detail", args=[item["id"]]))

    def test_new_record_appears_without_code_change(self):
        Technology.objects.create(name="Nowa", description="x", started_on=date(2026, 12, 1))
        _, data = self.get_json()
        self.assertIn("Nowa", [i["name"] for i in data["items"]])

    def test_empty_database(self):
        Technology.objects.all().delete()
        response, data = self.get_json()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(data, {"count": 0, "filters": {}, "items": []})

    def test_filter_learning(self):
        _, data = self.get_json("?learning=true")
        self.assertEqual(data["count"], 4)
        self.assertTrue(all(i["currently_learning"] for i in data["items"]))
        _, data = self.get_json("?learning=false")
        self.assertEqual({i["name"] for i in data["items"]}, {"Python", "HTML i CSS"})

    def test_filter_category_and_level(self):
        _, data = self.get_json("?category=web")
        self.assertEqual([i["name"] for i in data["items"]], ["Django"])
        _, data = self.get_json("?min_level=4")
        self.assertEqual(data["count"], 3)
        _, data = self.get_json("?learning=false&min_level=5")
        self.assertEqual(data["items"], [])

    def test_invalid_parameters_return_400(self):
        for query in ("?learning=abc", "?category=XYZ", "?min_level=9", "?min_level=-1"):
            response, data = self.get_json(query)
            self.assertEqual(response.status_code, 400, query)
            self.assertIn("error", data)

    def test_post_not_allowed(self):
        response = self.client.post(self.url)
        self.assertEqual(response.status_code, 405)

    def test_gallery_has_api_section(self):
        response = self.client.get(reverse("gallery"))
        self.assertContains(response, 'id="load-items"')
        self.assertContains(response, "Wczytaj dane")
        self.assertContains(response, 'id="api-results"')
        self.assertContains(response, "hobby/items.js")
        self.assertContains(response, '<option value="WEB">')
