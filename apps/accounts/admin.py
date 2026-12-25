from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from apps.accounts.models import Role, User


@admin.register(User)
class AccountAdmin(UserAdmin):
    """Administración de cuentas con su rol."""

    list_display = ("email", "username", "first_name", "last_name", "role_name", "is_active")
    list_filter = ("groups", "is_active", "is_staff")
    search_fields = ("email", "username", "first_name", "last_name")
    ordering = ("email",)
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "username", "first_name", "last_name", "groups", "password1", "password2"),
            },
        ),
    )

    @admin.display(description="rol")
    def role_name(self, user):
        """Rol que resulta de los grupos de la cuenta."""
        return user.role_label

    def get_queryset(self, request):
        return super().get_queryset(request).prefetch_related("groups")

    def save_related(self, request, form, formsets, change):
        """Asigna el rol Usuario a las cuentas nuevas creadas sin ningún rol."""
        super().save_related(request, form, formsets, change)
        if not change and form.instance.role is None:
            form.instance.assign_role(Role.USER)
