from rest_framework.permissions import BasePermission


class HasActionRole(BasePermission):
    """Permite la acción solo si el rol del usuario está autorizado en la vista."""

    message = "No tienes permiso para realizar esta acción. Si lo necesitas, pídelo a un supervisor."

    def has_permission(self, request, view):
        user = request.user
        if not (user and user.is_authenticated and user.is_active):
            return False
        return user.role in view.get_allowed_roles()
