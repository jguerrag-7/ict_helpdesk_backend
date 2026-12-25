from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction

from apps.accounts.models import Role, User


class Command(BaseCommand):
    """Copia a los grupos el rol guardado en la antigua columna de la tabla de usuarios."""

    help = "Copia los roles de la antigua columna a los grupos. Debe ejecutarse antes de migrate."

    LEGACY_COLUMN = "role"

    def handle(self, *args, **options):
        if not self.has_legacy_column():
            return
        table = connection.ops.quote_name(User._meta.db_table)
        column = connection.ops.quote_name(self.LEGACY_COLUMN)
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute(f"SELECT id, {column} FROM {table}")
                legacy_roles = dict(cursor.fetchall())
            unknown = sorted(set(legacy_roles.values()) - set(Role.values))
            if unknown:
                raise CommandError(f"Hay cuentas con roles desconocidos: {', '.join(unknown)}.")
            for user in User.objects.filter(pk__in=legacy_roles):
                user.assign_role(legacy_roles[user.pk])
        self.stdout.write(f"Roles copiados a grupos: {len(legacy_roles)} cuentas.")

    def has_legacy_column(self):
        """Indica si la tabla de usuarios todavía conserva la columna del rol."""
        with connection.cursor() as cursor:
            if User._meta.db_table not in connection.introspection.table_names(cursor):
                return False
            columns = connection.introspection.get_table_description(cursor, User._meta.db_table)
        return any(column.name == self.LEGACY_COLUMN for column in columns)
