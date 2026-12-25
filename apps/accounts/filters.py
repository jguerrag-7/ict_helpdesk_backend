from rest_framework.filters import OrderingFilter


class RoleOrderingFilter(OrderingFilter):
    """Permite ordenar por rol, que se obtiene de los grupos y no de una columna."""

    def get_ordering(self, request, queryset, view):
        ordering = super().get_ordering(request, queryset, view) or ()
        aliases = {"role": "effective_role", "-role": "-effective_role"}
        return [aliases.get(term, term) for term in ordering]
