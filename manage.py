import os
import sys


class ManagementEntryPoint:
    """Punto de entrada para los comandos de administración de Django."""

    SETTINGS_MODULE = "config.settings"

    def run(self, argv):
        """Ejecuta el comando recibido desde la línea de comandos."""
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", self.SETTINGS_MODULE)
        from django.core.management import execute_from_command_line

        execute_from_command_line(argv)


if __name__ == "__main__":
    ManagementEntryPoint().run(sys.argv)
