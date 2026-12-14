from django.core.cache import cache
from rest_framework import status
from rest_framework.test import APITestCase

from apps.accounts.models import Role, User

PASSWORD = "Clave-Segura#2026"


class AccountFactoryMixin:
    """Crea cuentas de prueba para cada rol."""

    def create_account(self, role, email):
        return User.objects.create_user(
            username=email.split("@")[0], email=email, password=PASSWORD, first_name="Ana", role=role
        )

    def setUp(self):
        cache.clear()
        self.user = self.create_account(Role.USER, "usuario@test.local")
        self.technician = self.create_account(Role.TECHNICIAN, "tecnico@test.local")
        self.supervisor = self.create_account(Role.SUPERVISOR, "supervisor@test.local")


class LoginTests(AccountFactoryMixin, APITestCase):
    """Pruebas del inicio de sesión con JWT."""

    def login(self, email, password=PASSWORD):
        return self.client.post("/api/auth/login/", {"email": email, "password": password}, format="json")

    def test_login_returns_tokens_profile_and_menu(self):
        response = self.login("USUARIO@test.local")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("access", response.data)
        self.assertIn("refresh", response.data)
        self.assertEqual(response.data["user"]["role"], Role.USER)
        self.assertEqual([item["key"] for item in response.data["user"]["menu"]], ["dashboard", "categories"])

    def test_login_with_wrong_password_returns_spanish_message(self):
        response = self.login("usuario@test.local", "incorrecta")
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertIn("contraseña no son correctos", str(response.data["detail"]))

    def test_login_is_throttled(self):
        for _ in range(5):
            self.login("usuario@test.local", "incorrecta")
        response = self.login("usuario@test.local", "incorrecta")
        self.assertEqual(response.status_code, status.HTTP_429_TOO_MANY_REQUESTS)

    def test_inactive_account_cannot_login(self):
        self.user.is_active = False
        self.user.save()
        self.assertEqual(self.login("usuario@test.local").status_code, status.HTTP_401_UNAUTHORIZED)

    def test_refresh_and_logout_blacklist_token(self):
        tokens = self.login("tecnico@test.local").data
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {tokens['access']}")
        refreshed = self.client.post("/api/auth/refresh/", {"refresh": tokens["refresh"]}, format="json")
        self.assertEqual(refreshed.status_code, status.HTTP_200_OK)
        logout = self.client.post("/api/auth/logout/", {"refresh": refreshed.data["refresh"]}, format="json")
        self.assertEqual(logout.status_code, status.HTTP_200_OK)
        reused = self.client.post("/api/auth/refresh/", {"refresh": refreshed.data["refresh"]}, format="json")
        self.assertEqual(reused.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_protected_endpoint_requires_token(self):
        self.assertEqual(self.client.get("/api/auth/me/").status_code, status.HTTP_401_UNAUTHORIZED)


class MenuTests(AccountFactoryMixin, APITestCase):
    """Pruebas del menú según el rol."""

    def menu_keys(self, account):
        self.client.force_authenticate(account)
        return [item["key"] for item in self.client.get("/api/menu/").data["items"]]

    def test_menu_by_role(self):
        self.assertEqual(self.menu_keys(self.user), ["dashboard", "categories"])
        self.assertEqual(self.menu_keys(self.technician), ["dashboard", "categories"])
        self.assertEqual(self.menu_keys(self.supervisor), ["dashboard", "categories", "users"])

    def test_profile_includes_permissions(self):
        self.client.force_authenticate(self.technician)
        permissions = self.client.get("/api/auth/me/").data["permissions"]
        self.assertTrue(permissions["categories"]["create"])
        self.assertFalse(permissions["categories"]["delete"])
        self.assertFalse(permissions["users"]["read"])


class PublicAccessTests(AccountFactoryMixin, APITestCase):
    """Pruebas de que no existe el registro público de cuentas."""

    def test_public_registration_is_not_available(self):
        response = self.client.post("/api/auth/register/", {"email": "x@test.local"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class UserManagementTests(AccountFactoryMixin, APITestCase):
    """Pruebas de la administración de cuentas."""

    def test_only_supervisor_can_list_users(self):
        for account, expected in (
            (self.user, status.HTTP_403_FORBIDDEN),
            (self.technician, status.HTTP_403_FORBIDDEN),
            (self.supervisor, status.HTTP_200_OK),
        ):
            self.client.force_authenticate(account)
            self.assertEqual(self.client.get("/api/users/").status_code, expected)

    def test_supervisor_creates_technician(self):
        self.client.force_authenticate(self.supervisor)
        payload = {
            "email": "otro@test.local",
            "username": "otro",
            "first_name": "Otro",
            "last_name": "Técnico",
            "role": Role.TECHNICIAN,
            "password": PASSWORD,
        }
        response = self.client.post("/api/users/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertNotIn("password", response.data)
        self.assertEqual(response.data["role"], Role.TECHNICIAN)

    def test_supervisor_rejects_weak_password(self):
        self.client.force_authenticate(self.supervisor)
        payload = {"email": "debil@test.local", "username": "debil", "role": Role.USER, "password": "12345678"}
        response = self.client.post("/api/users/", payload, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)

    def test_supervisor_cannot_deactivate_self(self):
        self.client.force_authenticate(self.supervisor)
        response = self.client.delete(f"/api/users/{self.supervisor.pk}/")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_delete_deactivates_account(self):
        self.client.force_authenticate(self.supervisor)
        response = self.client.delete(f"/api/users/{self.user.pk}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.user.refresh_from_db()
        self.assertFalse(self.user.is_active)
