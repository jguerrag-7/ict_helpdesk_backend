from rest_framework.routers import SimpleRouter

from apps.accounts.controllers import UserViewSet

app_name = "users"

router = SimpleRouter()
router.register("users", UserViewSet, basename="user")

urlpatterns = router.urls
