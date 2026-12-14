from django.db import connection
from django.http import JsonResponse
from django.views.generic import RedirectView
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.branding import BrandCatalog
from apps.core.menu import RoleMenuBuilder
from apps.core.mixins import NoStoreResponseMixin


class MenuController(NoStoreResponseMixin, APIView):
    """Devuelve el menú principal que corresponde al rol de la persona."""

    def get(self, request):
        return Response(RoleMenuBuilder(request.user).build())


class BrandController(APIView):
    """Entrega el nombre, la paleta, la tipografía y los recursos gráficos de la marca."""

    authentication_classes = ()
    permission_classes = (AllowAny,)

    def get(self, request):
        return Response(BrandCatalog(request).to_dict())


class HealthController(APIView):
    """Informa si el servidor y la base de datos están disponibles."""

    authentication_classes = ()
    permission_classes = (AllowAny,)
    throttle_classes = ()

    def get(self, request):
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
        except Exception:
            return Response(
                {"status": "error", "detail": "La base de datos no está disponible."},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        return Response({"status": "ok"})


class BrandAssetRedirectController(RedirectView):
    """Redirige las rutas estándar del navegador a los recursos de marca."""

    permanent = False
    asset_key = None

    def get_redirect_url(self, *args, **kwargs):
        return BrandCatalog().asset_url(self.asset_key)


class ApiRootController(APIView):
    """Presenta el servicio e indica las rutas principales."""

    authentication_classes = ()
    permission_classes = (AllowAny,)

    def get(self, request):
        return Response(
            {
                "name": BrandCatalog.NAME,
                "detail": "Servicio de la Mesa de Ayuda disponible.",
                "endpoints": {
                    "login": "/api/auth/login/",
                    "refresh": "/api/auth/refresh/",
                    "logout": "/api/auth/logout/",
                    "profile": "/api/auth/me/",
                    "menu": "/api/menu/",
                    "categories": "/api/categories/",
                    "users": "/api/users/",
                    "brand": "/api/brand/",
                    "health": "/api/health/",
                },
            }
        )


class JsonErrorController:
    """Responde los errores generales del servidor en formato JSON."""

    def __init__(self, status_code, message):
        self.status_code = status_code
        self.message = message

    def __call__(self, request, exception=None):
        return JsonResponse({"detail": self.message}, status=self.status_code)


not_found_handler = JsonErrorController(
    404, "No encontramos lo que buscas. Revisa la dirección e inténtalo de nuevo."
)
server_error_handler = JsonErrorController(
    500, "No pudimos completar la operación. Inténtalo de nuevo en unos minutos."
)
