from rest_framework import viewsets

from apps.accounts.models import Role
from apps.accounts.policies import AccessPolicy
from apps.categories.models import Category
from apps.categories.serializers import CategorySerializer
from apps.core.mixins import ActiveRecordsForRolesMixin, AuditTrailMixin, RolePermissionMixin


class CategoryViewSet(RolePermissionMixin, AuditTrailMixin, ActiveRecordsForRolesMixin, viewsets.ModelViewSet):
    """Crea, consulta, actualiza y elimina las categorías de las solicitudes."""

    queryset = Category.objects.select_related("created_by", "updated_by")
    serializer_class = CategorySerializer
    role_permissions = {
        "list": AccessPolicy.CATEGORY_READ,
        "retrieve": AccessPolicy.CATEGORY_READ,
        "create": AccessPolicy.CATEGORY_WRITE,
        "update": AccessPolicy.CATEGORY_WRITE,
        "partial_update": AccessPolicy.CATEGORY_WRITE,
        "destroy": AccessPolicy.CATEGORY_DELETE,
    }
    active_only_roles = (Role.USER,)
    search_fields = ("name", "description")
    ordering_fields = ("name", "created_at", "updated_at")
    ordering = ("name",)

    def get_queryset(self):
        queryset = super().get_queryset()
        is_active = self.request.query_params.get("is_active")
        if is_active in ("true", "false"):
            queryset = queryset.filter(is_active=is_active == "true")
        return queryset
