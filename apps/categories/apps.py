from django.apps import AppConfig


class CategoriesConfig(AppConfig):
    """Configuración del módulo de categorías de solicitudes."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.categories"
    label = "categories"
    verbose_name = "Categorías"
