from apps.accounts.models import Role


class AccessPolicy:
    """Define en un solo lugar qué puede hacer cada rol."""

    ALL_ROLES = (Role.USER, Role.TECHNICIAN, Role.SUPERVISOR)
    CATEGORY_READ = ALL_ROLES
    CATEGORY_WRITE = (Role.TECHNICIAN, Role.SUPERVISOR)
    CATEGORY_DELETE = (Role.SUPERVISOR,)
    CATEGORY_VIEW_INACTIVE = (Role.TECHNICIAN, Role.SUPERVISOR)
    USER_MANAGE = (Role.SUPERVISOR,)

    def __init__(self, user):
        self.user = user
        self.role = user.role if user and user.is_authenticated else None

    def can(self, roles):
        """Indica si el rol de la persona está entre los roles recibidos."""
        return self.role is not None and self.role in roles

    def capabilities(self):
        """Devuelve las acciones permitidas para la persona, agrupadas por módulo."""
        return {
            "categories": {
                "read": self.can(self.CATEGORY_READ),
                "create": self.can(self.CATEGORY_WRITE),
                "update": self.can(self.CATEGORY_WRITE),
                "delete": self.can(self.CATEGORY_DELETE),
            },
            "users": {
                "read": self.can(self.USER_MANAGE),
                "create": self.can(self.USER_MANAGE),
                "update": self.can(self.USER_MANAGE),
                "delete": self.can(self.USER_MANAGE),
            },
        }
