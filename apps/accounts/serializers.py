from django.contrib.auth import password_validation
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from rest_framework import serializers
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import Role, User
from apps.accounts.policies import AccessPolicy
from apps.core.menu import RoleMenuBuilder


class EmailNormalizationMixin:
    """Normaliza el correo electrónico y verifica que no esté registrado."""

    duplicated_email_message = "Ya existe una cuenta con ese correo electrónico."

    def validate_email(self, value):
        email = value.strip().lower()
        queryset = User.objects.filter(email__iexact=email)
        if getattr(self, "instance", None) is not None:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError(self.duplicated_email_message)
        return email


class PasswordPolicyMixin:
    """Aplica las reglas de seguridad de contraseñas del servidor."""

    def check_password_strength(self, password, user=None, field="password"):
        try:
            password_validation.validate_password(password, user)
        except DjangoValidationError as error:
            raise serializers.ValidationError({field: list(error.messages)})


class UserSerializer(serializers.ModelSerializer):
    """Datos públicos de una cuenta."""

    full_name = serializers.CharField(read_only=True)
    role = serializers.CharField(read_only=True)
    role_label = serializers.CharField(read_only=True)

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "username",
            "first_name",
            "last_name",
            "full_name",
            "role",
            "role_label",
            "is_active",
            "date_joined",
            "last_login",
        )
        read_only_fields = fields


class ProfileSerializer(UserSerializer):
    """Datos de la cuenta en sesión, con su menú y sus permisos."""

    menu = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()

    class Meta(UserSerializer.Meta):
        fields = UserSerializer.Meta.fields + ("menu", "permissions")
        read_only_fields = fields

    def get_menu(self, user):
        return RoleMenuBuilder(user).build()["items"]

    def get_permissions(self, user):
        return AccessPolicy(user).capabilities()


class UserCreateSerializer(EmailNormalizationMixin, PasswordPolicyMixin, serializers.ModelSerializer):
    """Datos para que un supervisor cree una cuenta con cualquier rol."""

    role = serializers.ChoiceField(choices=Role.choices, required=False)
    password = serializers.CharField(write_only=True, trim_whitespace=False, style={"input_type": "password"})

    class Meta:
        model = User
        fields = ("id", "email", "username", "first_name", "last_name", "role", "is_active", "password")
        read_only_fields = ("id",)

    def validate(self, attrs):
        candidate = User(**{key: value for key, value in attrs.items() if key not in ("password", "role")})
        self.check_password_strength(attrs["password"], candidate)
        return attrs

    def create(self, validated_data):
        password = validated_data.pop("password")
        return User.objects.create_user(password=password, **validated_data)

    def to_representation(self, instance):
        return UserSerializer(instance, context=self.context).data


class UserUpdateSerializer(EmailNormalizationMixin, serializers.ModelSerializer):
    """Datos que un supervisor puede cambiar en una cuenta existente."""

    role = serializers.ChoiceField(choices=Role.choices, required=False)

    class Meta:
        model = User
        fields = ("id", "email", "username", "first_name", "last_name", "role", "is_active")
        read_only_fields = ("id",)

    def validate(self, attrs):
        request = self.context["request"]
        if self.instance and self.instance.pk == request.user.pk:
            if attrs.get("role", self.instance.role) != self.instance.role:
                raise serializers.ValidationError({"role": "No puedes cambiar tu propio rol."})
            if attrs.get("is_active", True) is False:
                raise serializers.ValidationError({"is_active": "No puedes desactivar tu propia cuenta."})
        return attrs

    def update(self, instance, validated_data):
        role = validated_data.pop("role", None)
        with transaction.atomic():
            instance = super().update(instance, validated_data)
            if role is not None:
                instance.assign_role(role)
        return instance

    def to_representation(self, instance):
        return UserSerializer(instance, context=self.context).data


class LoginSerializer(TokenObtainPairSerializer):
    """Valida las credenciales y entrega los tokens con los datos de la sesión."""

    default_error_messages = {
        "no_active_account": "El correo electrónico o la contraseña no son correctos. Revísalos e inténtalo de nuevo."
    }

    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["role"] = user.role
        token["name"] = user.display_name
        return token

    def validate(self, attrs):
        attrs[self.username_field] = attrs.get(self.username_field, "").strip().lower()
        data = super().validate(attrs)
        data["user"] = ProfileSerializer(self.user, context=self.context).data
        return data


class LogoutSerializer(serializers.Serializer):
    """Invalida el token de actualización para cerrar la sesión."""

    refresh = serializers.CharField()

    default_error_messages = {"invalid_token": "La sesión ya estaba cerrada o no es válida."}

    def validate_refresh(self, value):
        try:
            token = RefreshToken(value)
        except TokenError:
            self.fail("invalid_token")
        if str(token.get("user_id")) != str(self.context["request"].user.pk):
            self.fail("invalid_token")
        self.token = token
        return value

    def save(self, **kwargs):
        try:
            self.token.blacklist()
        except TokenError:
            self.fail("invalid_token")


class ChangePasswordSerializer(PasswordPolicyMixin, serializers.Serializer):
    """Cambia la contraseña de la cuenta en sesión."""

    current_password = serializers.CharField(write_only=True, trim_whitespace=False)
    new_password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate_current_password(self, value):
        if not self.context["request"].user.check_password(value):
            raise serializers.ValidationError("La contraseña actual no es correcta.")
        return value

    def validate(self, attrs):
        if attrs["current_password"] == attrs["new_password"]:
            raise serializers.ValidationError({"new_password": "La nueva contraseña debe ser diferente de la actual."})
        self.check_password_strength(attrs["new_password"], self.context["request"].user, "new_password")
        return attrs

    def save(self, **kwargs):
        user = self.context["request"].user
        user.set_password(self.validated_data["new_password"])
        user.save(update_fields=["password", "updated_at"])
        return user
