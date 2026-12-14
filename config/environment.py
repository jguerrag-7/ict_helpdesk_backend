import os

from django.core.exceptions import ImproperlyConfigured


class Environment:
    """Lee las variables de entorno y las convierte al tipo de dato requerido."""

    TRUE_VALUES = frozenset({"1", "true", "yes", "on"})

    def __init__(self, source=None):
        self._source = source if source is not None else os.environ

    def get_str(self, key, default=""):
        """Devuelve el valor como texto sin espacios en los extremos."""
        return self._source.get(key, default).strip()

    def get_required(self, key):
        """Devuelve el valor o detiene el arranque si la variable no está definida."""
        value = self.get_str(key)
        if not value:
            raise ImproperlyConfigured(f"Falta la variable de entorno obligatoria {key}.")
        return value

    def get_secret(self, key, file_key):
        """Devuelve el secreto desde la variable o, si no existe, desde el archivo indicado."""
        value = self.get_str(key)
        if value:
            return value
        path = self.get_str(file_key)
        if path and os.path.isfile(path):
            with open(path, encoding="utf-8") as secret_file:
                value = secret_file.read().strip()
        if not value:
            raise ImproperlyConfigured(f"Falta la variable de entorno obligatoria {key} o el archivo {file_key}.")
        return value

    def get_bool(self, key, default=False):
        """Interpreta el valor como verdadero o falso."""
        value = self._source.get(key)
        if value is None:
            return default
        return value.strip().lower() in self.TRUE_VALUES

    def get_int(self, key, default=0):
        """Interpreta el valor como número entero."""
        value = self._source.get(key)
        return int(value) if value not in (None, "") else default

    def get_list(self, key, default=None):
        """Interpreta el valor como una lista separada por comas."""
        value = self._source.get(key)
        if value is None:
            return list(default or [])
        return [item.strip() for item in value.split(",") if item.strip()]
