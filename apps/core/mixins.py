from rest_framework.permissions import IsAuthenticated

from apps.core.permissions import HasActionRole


class RolePermissionMixin:
    """Controla el acceso a cada acción de la vista según el rol del usuario."""

    role_permissions = {}
    default_roles = ()

    def get_current_action(self):
        """Devuelve la acción en curso o, si no existe, el método HTTP."""
        return getattr(self, "action", None) or self.request.method.lower()

    def get_allowed_roles(self):
        """Devuelve los roles autorizados para la acción en curso."""
        return tuple(self.role_permissions.get(self.get_current_action(), self.default_roles))

    def get_permissions(self):
        return [IsAuthenticated(), HasActionRole()]


class AuditTrailMixin:
    """Guarda el usuario que crea o actualiza un registro."""

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user, updated_by=self.request.user)

    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)


class ActiveRecordsForRolesMixin:
    """Limita a los registros activos lo que ven los roles indicados."""

    active_only_roles = ()
    active_field = "is_active"

    def get_queryset(self):
        queryset = super().get_queryset()
        if self.request.user.role in self.active_only_roles:
            return queryset.filter(**{self.active_field: True})
        return queryset


class NoStoreResponseMixin:
    """Evita que el navegador o un intermediario guarden en caché la respuesta."""

    def finalize_response(self, request, response, *args, **kwargs):
        response = super().finalize_response(request, response, *args, **kwargs)
        response["Cache-Control"] = "no-store"
        response["Pragma"] = "no-cache"
        return response
