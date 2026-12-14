from django.apps import AppConfig


class AccountsConfig(AppConfig):
    """Configuración del módulo de cuentas, roles e inicio de sesión."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.accounts"
    label = "accounts"
    verbose_name = "Cuentas"
