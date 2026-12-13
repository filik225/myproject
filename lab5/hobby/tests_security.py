"""Testy bezpieczeństwa z laboratorium 7: XSS, CSRF, CORS i ciasteczka."""

import json
import re
from datetime import date

from django.conf import settings
from django.contrib.auth.models import User
from django.test import Client, TestCase, override_settings
from django.urls import reverse

from tasks.models import Task

from .models import Technology

XSS = "<script>alert('XSS')</script>"
ESCAPED = "&lt;script&gt;alert(&#x27;XSS&#x27;)&lt;/script&gt;"
ALLOWED_ORIGIN = "http://127.0.0.1:5500"
OTHER_ORIGIN = "http://127.0.0.1:5501"


class XssTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.tech = Technology.objects.create(
            name=XSS, category="WEB", description=f"Opis {XSS}",
            skill_level=2, started_on=date(2026, 12, 1),
        )

    def test_gallery_escapes_user_data(self):
        response = self.client.get(reverse("gallery"))
        self.assertContains(response, ESCAPED)
        self.assertNotContains(response, XSS)

    def test_detail_escapes_user_data(self):
        response = self.client.get(reverse("gallery_detail", args=[self.tech.pk]))
        self.assertContains(response, ESCAPED)
        self.assertNotContains(response, XSS)

    def test_api_returns_text_unchanged(self):
        # JSON przenosi dane bez zmian, a o bezpiecznym wstawieniu decyduje frontend
        response = self.client.get(reverse("api_items"))
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertEqual(response.json()["items"][0]["name"], XSS)

    def test_task_with_script_is_saved_as_text(self):
        response = self.client.post(
            "/api/tasks/", data=json.dumps({"title": XSS}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Task.objects.get().title, XSS)

    def test_no_safe_filter_in_templates(self):
        for template in sorted(settings.BASE_DIR.glob("*/templates/**/*.html")):
            text = template.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"\|\s*safe\b", template.name)
            self.assertNotIn("autoescape off", text, template.name)

    def test_javascript_uses_text_content(self):
        for script in sorted(settings.BASE_DIR.glob("*/static/**/*.js")):
            text = script.read_text(encoding="utf-8")
            self.assertNotRegex(text, r"\.(innerHTML|outerHTML)\s*=", script.name)
            self.assertNotIn("insertAdjacentHTML", text, script.name)
            self.assertNotIn("document.write", text, script.name)
            self.assertIn("textContent", text, script.name)


class CsrfTests(TestCase):
    def setUp(self):
        self.client = Client(enforce_csrf_checks=True)

    def get_token(self):
        response = self.client.get(reverse("taskboard"))
        return response.cookies["csrftoken"].value

    def post_task(self, **headers):
        return self.client.post(
            "/api/tasks/", data=json.dumps({"title": "Test CSRF"}),
            content_type="application/json", **headers,
        )

    def test_middleware_enabled(self):
        self.assertIn("django.middleware.csrf.CsrfViewMiddleware", settings.MIDDLEWARE)

    def test_no_csrf_exempt_in_code(self):
        for module in sorted(settings.BASE_DIR.glob("*/*.py")):
            if module.name.startswith("tests"):
                continue
            self.assertNotIn("csrf_exempt", module.read_text(encoding="utf-8"), module)

    def test_form_has_csrf_token(self):
        response = self.client.get(reverse("taskboard"))
        self.assertContains(response, 'name="csrfmiddlewaretoken"')

    def test_post_with_valid_token_returns_201(self):
        token = self.get_token()
        response = self.post_task(HTTP_X_CSRFTOKEN=token)
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Task.objects.count(), 1)

    def test_post_without_token_returns_403(self):
        self.get_token()  # ciasteczko jest, ale brak nagłówka X-CSRFToken
        response = self.post_task()
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response.json()["error"], "Brak albo niepoprawny token CSRF.")
        self.assertEqual(Task.objects.count(), 0)

    def test_post_with_invalid_token_returns_403(self):
        self.get_token()
        response = self.post_task(HTTP_X_CSRFTOKEN="x" * 32)
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Task.objects.count(), 0)

    def test_patch_and_delete_need_token(self):
        task = Task.objects.create(title="Chronione")
        self.get_token()
        patch = self.client.patch(
            f"/api/tasks/{task.pk}/", data=json.dumps({"completed": True}),
            content_type="application/json",
        )
        delete = self.client.delete(f"/api/tasks/{task.pk}/")
        self.assertEqual((patch.status_code, delete.status_code), (403, 403))
        self.assertTrue(Task.objects.filter(pk=task.pk, completed=False).exists())

    def test_html_page_keeps_default_403_page(self):
        response = self.client.post(reverse("home"))
        self.assertEqual(response.status_code, 403)
        self.assertNotEqual(response["Content-Type"], "application/json")


class CorsTests(TestCase):
    def test_cors_test_endpoint(self):
        response = self.client.get(reverse("cors_test"))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"message": "Odpowiedz z Django", "status": "ok"})

    def test_cors_test_is_read_only(self):
        response = self.client.post(reverse("cors_test"))
        self.assertEqual(response.status_code, 405)

    def test_allowed_origin_gets_header(self):
        response = self.client.get(reverse("cors_test"), HTTP_ORIGIN=ALLOWED_ORIGIN)
        self.assertEqual(response["Access-Control-Allow-Origin"], ALLOWED_ORIGIN)
        self.assertNotIn("Access-Control-Allow-Credentials", response)

    def test_other_origin_gets_no_header(self):
        response = self.client.get(reverse("cors_test"), HTTP_ORIGIN=OTHER_ORIGIN)
        self.assertEqual(response.status_code, 200)  # serwer odpowiada, ale przeglądarka nie odda danych skryptowi
        self.assertNotIn("Access-Control-Allow-Origin", response)

    def test_no_wildcard(self):
        self.assertFalse(getattr(settings, "CORS_ALLOW_ALL_ORIGINS", False))
        self.assertNotIn("*", settings.CORS_ALLOWED_ORIGINS)

    @override_settings(CORS_ALLOWED_ORIGINS=[])
    def test_origin_removed_from_config(self):
        response = self.client.get(reverse("cors_test"), HTTP_ORIGIN=ALLOWED_ORIGIN)
        self.assertNotIn("Access-Control-Allow-Origin", response)

    def test_preflight_for_allowed_origin(self):
        response = self.client.options(
            "/api/tasks/", HTTP_ORIGIN=ALLOWED_ORIGIN,
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
            HTTP_ACCESS_CONTROL_REQUEST_HEADERS="content-type",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Access-Control-Allow-Origin"], ALLOWED_ORIGIN)
        self.assertIn("POST", response["Access-Control-Allow-Methods"])

    def test_preflight_for_other_origin(self):
        response = self.client.options(
            "/api/tasks/", HTTP_ORIGIN=OTHER_ORIGIN,
            HTTP_ACCESS_CONTROL_REQUEST_METHOD="POST",
        )
        self.assertNotIn("Access-Control-Allow-Origin", response)

    def test_cors_does_not_bypass_csrf(self):
        client = Client(enforce_csrf_checks=True)
        response = client.post(
            "/api/tasks/", data=json.dumps({"title": "Z innego originu"}),
            content_type="application/json", HTTP_ORIGIN=ALLOWED_ORIGIN,
        )
        self.assertEqual(response.status_code, 403)
        self.assertEqual(response["Access-Control-Allow-Origin"], ALLOWED_ORIGIN)
        self.assertEqual(Task.objects.count(), 0)

    def test_html_pages_have_no_cors_headers(self):
        response = self.client.get(reverse("home"), HTTP_ORIGIN=ALLOWED_ORIGIN)
        self.assertNotIn("Access-Control-Allow-Origin", response)


class CookieTests(TestCase):
    def login_cookie(self):
        User.objects.create_superuser("admin", "admin@example.com", "haslo-testowe-123")
        response = self.client.post(
            "/admin/login/", {"username": "admin", "password": "haslo-testowe-123"},
        )
        self.assertEqual(response.status_code, 302)
        return response.cookies[settings.SESSION_COOKIE_NAME]

    def test_settings(self):
        self.assertTrue(settings.SESSION_COOKIE_HTTPONLY)
        self.assertEqual(settings.SESSION_COOKIE_SAMESITE, "Lax")
        self.assertEqual(settings.CSRF_COOKIE_SAMESITE, "Lax")
        # Secure zależy od środowiska (HTTPS na serwerze), dla sesji i CSRF tak samo
        self.assertEqual(settings.SESSION_COOKIE_SECURE, settings.CSRF_COOKIE_SECURE)

    def test_session_cookie_flags(self):
        cookie = self.login_cookie()
        self.assertTrue(cookie["httponly"])
        self.assertEqual(cookie["samesite"], "Lax")

    @override_settings(SESSION_COOKIE_SECURE=True, CSRF_COOKIE_SECURE=True)
    def test_secure_flag_in_production(self):
        cookie = self.login_cookie()
        self.assertTrue(cookie["secure"])
        csrf = self.client.get(reverse("taskboard")).cookies["csrftoken"]
        self.assertTrue(csrf["secure"])

    def test_session_stored_in_database(self):
        from django.contrib.sessions.models import Session

        cookie = self.login_cookie()
        session = Session.objects.get(session_key=cookie.value)
        self.assertIn("_auth_user_id", session.get_decoded())
