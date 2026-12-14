from django.db import models
from django.db.models.functions import Lower

from apps.core.models import AuditModelMixin, TimeStampedModelMixin


class Category(TimeStampedModelMixin, AuditModelMixin):
    """Categoría con la que se clasifican las solicitudes de soporte técnico."""

    name = models.CharField("nombre", max_length=80)
    description = models.TextField("descripción", max_length=500, blank=True)
    is_active = models.BooleanField("activa", default=True)

    class Meta:
        verbose_name = "categoría"
        verbose_name_plural = "categorías"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                Lower("name"),
                name="unique_category_name_case_insensitive",
                violation_error_message="Ya existe una categoría con ese nombre.",
            )
        ]

    def __str__(self):
        return self.name
