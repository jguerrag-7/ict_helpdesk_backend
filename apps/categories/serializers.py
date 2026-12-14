from rest_framework import serializers

from apps.categories.models import Category


class CategorySerializer(serializers.ModelSerializer):
    """Datos de una categoría de solicitudes."""

    created_by_name = serializers.SerializerMethodField()
    updated_by_name = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = (
            "id",
            "name",
            "description",
            "is_active",
            "created_at",
            "updated_at",
            "created_by_name",
            "updated_by_name",
        )
        read_only_fields = ("id", "created_at", "updated_at", "created_by_name", "updated_by_name")
        extra_kwargs = {
            "name": {
                "error_messages": {
                    "blank": "Escribe el nombre de la categoría.",
                    "required": "Escribe el nombre de la categoría.",
                    "max_length": "El nombre puede tener hasta 80 caracteres.",
                }
            },
            "description": {"error_messages": {"max_length": "La descripción puede tener hasta 500 caracteres."}},
        }

    def get_created_by_name(self, category):
        return str(category.created_by) if category.created_by else None

    def get_updated_by_name(self, category):
        return str(category.updated_by) if category.updated_by else None

    def validate_name(self, value):
        name = " ".join(value.split())
        if len(name) < 3:
            raise serializers.ValidationError("El nombre debe tener al menos 3 caracteres.")
        queryset = Category.objects.filter(name__iexact=name)
        if self.instance is not None:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError("Ya existe una categoría con ese nombre.")
        return name

    def validate_description(self, value):
        return value.strip()
