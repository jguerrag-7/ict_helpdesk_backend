from rest_framework import generics, mixins, status, viewsets
from rest_framework.filters import SearchFilter
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

from apps.accounts.filters import RoleOrderingFilter
from apps.accounts.models import User
from apps.accounts.policies import AccessPolicy
from apps.accounts.serializers import (
    ChangePasswordSerializer,
    LoginSerializer,
    LogoutSerializer,
    ProfileSerializer,
    UserCreateSerializer,
    UserSerializer,
    UserUpdateSerializer,
)
from apps.core.mixins import NoStoreResponseMixin, RolePermissionMixin


class ScopedThrottleMixin:
    """Aplica un límite de intentos propio a la vista según su alcance."""

    throttle_classes = (ScopedRateThrottle,)


class LoginController(ScopedThrottleMixin, NoStoreResponseMixin, TokenObtainPairView):
    """Inicia sesión con correo electrónico y contraseña y entrega los tokens JWT."""

    serializer_class = LoginSerializer
    throttle_scope = "login"


class RefreshController(ScopedThrottleMixin, NoStoreResponseMixin, TokenRefreshView):
    """Renueva el token de acceso a partir del token de actualización."""

    throttle_scope = "refresh"


class LogoutController(NoStoreResponseMixin, generics.GenericAPIView):
    """Cierra la sesión invalidando el token de actualización."""

    serializer_class = LogoutSerializer
    permission_classes = (IsAuthenticated,)

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"detail": "Cerraste sesión correctamente."}, status=status.HTTP_200_OK)


class ProfileController(NoStoreResponseMixin, generics.RetrieveAPIView):
    """Devuelve los datos de la cuenta en sesión, su menú y sus permisos."""

    serializer_class = ProfileSerializer
    permission_classes = (IsAuthenticated,)

    def get_object(self):
        return self.request.user


class ChangePasswordController(NoStoreResponseMixin, generics.GenericAPIView):
    """Cambia la contraseña de la cuenta en sesión."""

    serializer_class = ChangePasswordSerializer
    permission_classes = (IsAuthenticated,)

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(
            {"detail": "Actualizamos tu contraseña. Vuelve a iniciar sesión para continuar."},
            status=status.HTTP_200_OK,
        )


class UserViewSet(
    RolePermissionMixin,
    NoStoreResponseMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    """Permite a los supervisores administrar las cuentas y sus roles."""

    queryset = User.objects.with_effective_role().prefetch_related("groups")
    default_roles = AccessPolicy.USER_MANAGE
    filter_backends = (SearchFilter, RoleOrderingFilter)
    search_fields = ("email", "username", "first_name", "last_name")
    ordering_fields = ("email", "first_name", "last_name", "role", "date_joined")
    ordering = ("first_name", "last_name", "email")

    def get_queryset(self):
        queryset = super().get_queryset()
        role = self.request.query_params.get("role")
        if role:
            queryset = queryset.filter(effective_role=role)
        return queryset

    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        if self.action in ("update", "partial_update"):
            return UserUpdateSerializer
        return UserSerializer

    def destroy(self, request, *args, **kwargs):
        user = self.get_object()
        if user.pk == request.user.pk:
            return Response(
                {"detail": "No puedes desactivar tu propia cuenta."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        user.is_active = False
        user.save(update_fields=["is_active", "updated_at"])
        return Response(status=status.HTTP_204_NO_CONTENT)
