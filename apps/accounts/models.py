from django.contrib.auth.models import AbstractUser, Group, UserManager
from django.db import models, transaction
from django.db.models import Case, Exists, OuterRef, Value, When


class Role(models.TextChoices):
    """Roles de la Mesa de Ayuda, de menor a mayor jerarquía. Cada uno es un grupo de Django."""

    USER = "user", "Usuario"
    TECHNICIAN = "technician", "Técnico"
    SUPERVISOR = "supervisor", "Supervisor"

    @property
    def group_name(self):
        """Nombre del grupo de Django que representa el rol."""
        return self.label

    @classmethod
    def by_priority(cls):
        """Devuelve los roles de mayor a menor jerarquía."""
        return tuple(reversed(cls))

    @classmethod
    def ensure_groups(cls):
        """Crea los grupos de los roles que todavía no existen."""
        for role in cls:
            Group.objects.get_or_create(name=role.group_name)


class AccountManager(UserManager):
    """Crea cuentas con el correo electrónico normalizado y el rol adecuado."""

    def create_user(self, username, email=None, password=None, **extra_fields):
        role = extra_fields.pop("role", Role.USER)
        with transaction.atomic(using=self._db):
            user = super().create_user(username, self.normalize_email(email).lower(), password, **extra_fields)
            user.assign_role(role)
        return user

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        role = extra_fields.pop("role", Role.SUPERVISOR)
        with transaction.atomic(using=self._db):
            user = super().create_superuser(username, self.normalize_email(email).lower(), password, **extra_fields)
            user.assign_role(role)
        return user

    def with_effective_role(self):
        """Agrega a la consulta el rol de cada cuenta para poder filtrar y ordenar por él."""
        memberships = User.groups.through.objects.filter(user_id=OuterRef("pk"))
        return self.get_queryset().annotate(
            effective_role=Case(
                *(
                    When(Exists(memberships.filter(group__name=role.group_name)), then=Value(role.value))
                    for role in Role.by_priority()
                ),
                default=Value(""),
                output_field=models.CharField(),
            )
        )


class User(AbstractUser):
    """Cuenta de una persona que usa la Mesa de Ayuda. Su rol depende de sus grupos."""

    email = models.EmailField("correo electrónico", unique=True)
    updated_at = models.DateTimeField("fecha de actualización", auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    objects = AccountManager()

    class Meta:
        verbose_name = "usuario"
        verbose_name_plural = "usuarios"
        ordering = ["id"]

    def __str__(self):
        return self.full_name or self.email

    @property
    def full_name(self):
        """Nombre y apellido de la persona."""
        return self.get_full_name().strip()

    @property
    def display_name(self):
        """Nombre para mostrar en la interfaz."""
        return self.first_name or self.username

    @property
    def role(self):
        """Rol de mayor jerarquía entre los grupos de la persona, o None si no tiene ninguno."""
        names = {group.name for group in self.groups.all()}
        return next((role for role in Role.by_priority() if role.group_name in names), None)

    @property
    def role_label(self):
        """Nombre del rol para mostrar en la interfaz."""
        role = self.role
        return role.label if role else ""

    def assign_role(self, role):
        """Deja a la persona solo en el grupo del rol recibido, sin tocar los grupos ajenos a los roles."""
        role = Role(role)
        with transaction.atomic():
            group, _ = Group.objects.get_or_create(name=role.group_name)
            others = [item.group_name for item in Role if item is not role]
            self.groups.remove(*self.groups.filter(name__in=others))
            self.groups.add(group)

    def has_role(self, *roles):
        """Indica si la persona tiene alguno de los roles recibidos."""
        return self.role in roles

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        super().save(*args, **kwargs)
