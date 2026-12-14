import logging

from rest_framework import status
from rest_framework.exceptions import ParseError, Throttled
from rest_framework.response import Response
from rest_framework.views import exception_handler


class ApiExceptionHandler:
    """Convierte los errores de la API en mensajes claros para la persona usuaria."""

    UNEXPECTED_MESSAGE = "No pudimos completar la operación. Inténtalo de nuevo en unos minutos."
    THROTTLED_MESSAGE = "Hiciste demasiados intentos seguidos. Espera {seconds} segundos e inténtalo de nuevo."
    PARSE_ERROR_MESSAGE = "No pudimos leer los datos enviados. Revisa que sean JSON válido en UTF-8."

    def __init__(self):
        self.logger = logging.getLogger("apps.api")

    def __call__(self, exc, context):
        response = exception_handler(exc, context)
        if response is None:
            self.logger.exception("Error no controlado en la API", exc_info=exc)
            return Response({"detail": self.UNEXPECTED_MESSAGE}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        if isinstance(exc, Throttled):
            response.data = {"detail": self.THROTTLED_MESSAGE.format(seconds=int(exc.wait or 60))}
        if isinstance(exc, ParseError):
            response.data = {"detail": self.PARSE_ERROR_MESSAGE}
        return response


api_exception_handler = ApiExceptionHandler()
