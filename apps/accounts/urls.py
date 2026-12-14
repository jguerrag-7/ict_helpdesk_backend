from django.urls import path

from apps.accounts.controllers import (
    ChangePasswordController,
    LoginController,
    LogoutController,
    ProfileController,
    RefreshController,
)

app_name = "accounts"

urlpatterns = [
    path("login/", LoginController.as_view(), name="login"),
    path("refresh/", RefreshController.as_view(), name="refresh"),
    path("logout/", LogoutController.as_view(), name="logout"),
    path("me/", ProfileController.as_view(), name="me"),
    path("change-password/", ChangePasswordController.as_view(), name="change-password"),
]
