from django.contrib.auth.models import AbstractUser, UserManager
from django.db import models


class Role(models.TextChoices):
    """Roles disponibles en la Mesa de Ayuda."""

    USER = "user", "Usuario"
    TECHNICIAN = "technician", "Técnico"
    SUPERVISOR = "supervisor", "Supervisor"


class AccountManager(UserManager):
    """Crea cuentas con el correo electrónico normalizado y el rol adecuado."""

    def create_user(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault("role", Role.USER)
        return super().create_user(username, self.normalize_email(email).lower(), password, **extra_fields)

    def create_superuser(self, username, email=None, password=None, **extra_fields):
        extra_fields.setdefault("role", Role.SUPERVISOR)
        return super().create_superuser(username, self.normalize_email(email).lower(), password, **extra_fields)


class User(AbstractUser):
    """Cuenta de una persona que usa la Mesa de Ayuda, con su rol asignado."""

    email = models.EmailField("correo electrónico", unique=True)
    role = models.CharField("rol", max_length=20, choices=Role.choices, default=Role.USER, db_index=True)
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

    def has_role(self, *roles):
        """Indica si la persona tiene alguno de los roles recibidos."""
        return self.role in roles

    def save(self, *args, **kwargs):
        self.email = self.email.strip().lower()
        super().save(*args, **kwargs)
