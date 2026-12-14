from django.core.cache import cache
from django.test import override_settings
from rest_framework import status
from rest_framework.test import APITestCase


@override_settings(
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {"BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage"},
    }
)
class PublicEndpointTests(APITestCase):
    """Pruebas de los servicios públicos y los encabezados de seguridad."""

    def setUp(self):
        cache.clear()

    def test_health(self):
        self.assertEqual(self.client.get("/api/health/").data["status"], "ok")

    def test_brand_exposes_name_palette_and_assets(self):
        data = self.client.get("/api/brand/").data
        self.assertEqual(data["name"], "J&G Mesa de Ayuda TI")
        self.assertEqual(data["palette"]["marino"], "#162759")
        self.assertTrue(data["assets"]["logo_horizontal"].endswith("/static/brand/logo-horizontal.png"))

    def test_security_headers(self):
        response = self.client.get("/api/health/")
        self.assertEqual(response["X-Frame-Options"], "DENY")
        self.assertEqual(response["X-Content-Type-Options"], "nosniff")
        self.assertIn("default-src 'self'", response["Content-Security-Policy"])
        self.assertEqual(response["Cache-Control"], "no-store")

    def test_not_found_returns_json(self):
        response = self.client.get("/api/does-not-exist/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_malformed_json_returns_spanish_message(self):
        response = self.client.post("/api/auth/login/", data="{mal", content_type="application/json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("No pudimos leer", response.data["detail"])
