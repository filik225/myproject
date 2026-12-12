import json

from django.test import Client, TestCase
from django.urls import reverse

from .models import Task


class TaskApiTests(TestCase):
    def setUp(self):
        self.active = Task.objects.create(title="Napisać API")
        self.done = Task.objects.create(title="Zrobić migracje", completed=True)
        self.list_url = reverse("api_task_list")

    def detail_url(self, pk):
        return reverse("api_task_detail", args=[pk])

    def send(self, method, url, data):
        return getattr(self.client, method)(
            url, data=json.dumps(data), content_type="application/json"
        )

    # --- GET ---
    def test_get_returns_json_list(self):
        response = self.client.get(self.list_url)
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(len(data), 2)
        self.assertEqual(set(data[0]), {"id", "title", "completed", "created_at"})
        # najnowsze pierwsze
        self.assertEqual(data[0]["id"], self.done.id)

    # --- POST ---
    def test_post_creates_task(self):
        response = self.send("post", self.list_url, {"title": "  Nowe zadanie  "})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["title"], "Nowe zadanie")
        self.assertFalse(response.json()["completed"])
        self.assertTrue(Task.objects.filter(title="Nowe zadanie").exists())

    def test_post_empty_title_is_rejected(self):
        for title in ("", "    ", None, 123):
            response = self.send("post", self.list_url, {"title": title})
            self.assertEqual(response.status_code, 400, title)
            self.assertIn("error", response.json())
        self.assertEqual(Task.objects.count(), 2)

    def test_post_too_long_title_is_rejected(self):
        response = self.send("post", self.list_url, {"title": "x" * 201})
        self.assertEqual(response.status_code, 400)

    def test_post_invalid_json(self):
        response = self.client.post(self.list_url, data="{nie json", content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["error"], "Niepoprawny format JSON.")

    def test_post_json_array_rejected(self):
        response = self.send("post", self.list_url, ["a"])
        self.assertEqual(response.status_code, 400)

    # --- PATCH ---
    def test_patch_toggles_status(self):
        response = self.send("patch", self.detail_url(self.active.pk), {"completed": True})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["completed"])
        self.active.refresh_from_db()
        self.assertTrue(self.active.completed)

        response = self.send("patch", self.detail_url(self.active.pk), {"completed": False})
        self.active.refresh_from_db()
        self.assertFalse(self.active.completed)

    def test_patch_rejects_non_boolean(self):
        response = self.send("patch", self.detail_url(self.active.pk), {"completed": "tak"})
        self.assertEqual(response.status_code, 400)
        self.active.refresh_from_db()
        self.assertFalse(self.active.completed)

    def test_patch_without_fields(self):
        response = self.send("patch", self.detail_url(self.active.pk), {})
        self.assertEqual(response.status_code, 400)

    def test_patch_missing_id(self):
        response = self.send("patch", self.detail_url(99999), {"completed": True})
        self.assertEqual(response.status_code, 404)
        self.assertIn("99999", response.json()["error"])

    # --- DELETE ---
    def test_delete_removes_task(self):
        response = self.client.delete(self.detail_url(self.active.pk))
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Task.objects.filter(pk=self.active.pk).exists())

    def test_delete_missing_id(self):
        response = self.client.delete(self.detail_url(99999))
        self.assertEqual(response.status_code, 404)

    # --- metody i CSRF ---
    def test_wrong_methods_return_405(self):
        self.assertEqual(self.client.put(self.list_url).status_code, 405)
        self.assertEqual(self.client.get(self.detail_url(self.active.pk)).status_code, 405)

    def test_csrf_required_for_modifying_requests(self):
        csrf_client = Client(enforce_csrf_checks=True)
        response = csrf_client.post(
            self.list_url, data=json.dumps({"title": "bez tokenu"}), content_type="application/json"
        )
        self.assertEqual(response.status_code, 403)
        response = csrf_client.delete(self.detail_url(self.active.pk))
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Task.objects.count(), 2)

    def test_csrf_token_from_page_allows_post(self):
        csrf_client = Client(enforce_csrf_checks=True)
        page = csrf_client.get(reverse("taskboard"))
        token = page.cookies["csrftoken"].value
        response = csrf_client.post(
            self.list_url, data=json.dumps({"title": "z tokenem"}),
            content_type="application/json", headers={"X-CSRFToken": token},
        )
        self.assertEqual(response.status_code, 201)


class TaskBoardPageTests(TestCase):
    def test_page_renders_form_and_script(self):
        response = self.client.get(reverse("taskboard"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="task-form"')
        self.assertContains(response, "csrfmiddlewaretoken")
        self.assertContains(response, "tasks/taskboard.js")
        self.assertContains(response, 'data-filter="completed"')

    def test_nav_has_taskboard_link(self):
        response = self.client.get(reverse("home"))
        self.assertContains(response, reverse("taskboard"))
