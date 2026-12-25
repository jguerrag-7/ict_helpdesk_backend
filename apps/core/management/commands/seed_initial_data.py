from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from apps.accounts.models import Role, User
from apps.categories.models import Category
from config.environment import Environment


class InitialDataSeeder:
    """Crea los grupos de roles, las cuentas y las categorías iniciales sin duplicar las que ya existen."""

    DEFAULT_CATEGORIES = (
        ("Equipos", "Computadoras, monitores, teclados y otros equipos de trabajo."),
        ("Redes e internet", "Conexión a internet, red inalámbrica y red interna."),
        ("Software", "Instalación, actualización y fallas de programas."),
        ("Accesos y cuentas", "Contraseñas, permisos y acceso a sistemas."),
        ("Impresoras", "Impresión, escaneo y consumibles."),
        ("Correo electrónico", "Envío, recepción y configuración del correo electrónico."),
    )

    def __init__(self, environment, output):
        self.env = environment
        self.output = output

    def run(self):
        """Ejecuta la carga completa dentro de una transacción."""
        with transaction.atomic():
            Role.ensure_groups()
            supervisor = self.seed_supervisor()
            if self.env.get_bool("SEED_DEMO_USERS", False):
                self.seed_demo_users()
            self.seed_categories(supervisor)

    def seed_supervisor(self):
        """Crea la cuenta del supervisor principal si no existe."""
        email = self.env.get_str("SUPERVISOR_EMAIL").lower()
        password = self.env.get_str("SUPERVISOR_PASSWORD")
        if not email or not password:
            self.output("No se creó el supervisor: faltan SUPERVISOR_EMAIL o SUPERVISOR_PASSWORD.")
            return None
        existing = User.objects.filter(email=email).first()
        if existing:
            self.output(f"El supervisor {email} ya existe.")
            return existing
        self.ensure_strong_password(password, "SUPERVISOR_PASSWORD")
        supervisor = User.objects.create_superuser(
            username=self.env.get_str("SUPERVISOR_USERNAME", "supervisor"),
            email=email,
            password=password,
            first_name=self.env.get_str("SUPERVISOR_FIRST_NAME", "Supervisor"),
            last_name=self.env.get_str("SUPERVISOR_LAST_NAME", "General"),
        )
        self.output(f"Supervisor creado: {email}.")
        return supervisor

    def seed_demo_users(self):
        """Crea una cuenta de técnico y otra de usuario para pruebas."""
        password = self.env.get_str("DEMO_USERS_PASSWORD")
        if not password:
            self.output("No se crearon cuentas de prueba: falta DEMO_USERS_PASSWORD.")
            return
        self.ensure_strong_password(password, "DEMO_USERS_PASSWORD")
        accounts = (
            ("tecnico", self.env.get_str("DEMO_TECHNICIAN_EMAIL").lower(), "Técnica", "De Soporte", Role.TECHNICIAN),
            ("usuario", self.env.get_str("DEMO_USER_EMAIL").lower(), "Usuario", "De Prueba", Role.USER),
        )
        for username, email, first_name, last_name, role in accounts:
            if not email:
                self.output(f"No se creó la cuenta de prueba de {role.label.lower()}: falta su correo electrónico.")
                continue
            if User.objects.filter(email=email).exists():
                continue
            User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                role=role,
            )
            self.output(f"Cuenta de prueba creada: {email}.")

    def ensure_strong_password(self, password, variable):
        """Detiene la carga si la contraseña definida en el entorno es débil."""
        try:
            password_validation.validate_password(password)
        except ValidationError as error:
            raise CommandError(f"La contraseña de {variable} no es segura: {' '.join(error.messages)}")

    def seed_categories(self, author):
        """Crea las categorías base si todavía no existen."""
        for name, description in self.DEFAULT_CATEGORIES:
            _, created = Category.objects.get_or_create(
                name__iexact=name,
                defaults={"name": name, "description": description, "created_by": author, "updated_by": author},
            )
            if created:
                self.output(f"Categoría creada: {name}.")


class Command(BaseCommand):
    """Carga el supervisor principal, las cuentas de prueba y las categorías base."""

    help = "Carga el supervisor principal, las cuentas de prueba y las categorías base."

    def handle(self, *args, **options):
        InitialDataSeeder(Environment(), self.stdout.write).run()
        self.stdout.write(self.style.SUCCESS("Datos iniciales listos."))
