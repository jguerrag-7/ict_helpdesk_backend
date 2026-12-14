from django.urls import path

from apps.core.controllers import ApiRootController, BrandController, HealthController, MenuController

app_name = "core"

urlpatterns = [
    path("", ApiRootController.as_view(), name="root"),
    path("menu/", MenuController.as_view(), name="menu"),
    path("brand/", BrandController.as_view(), name="brand"),
    path("health/", HealthController.as_view(), name="health"),
]
