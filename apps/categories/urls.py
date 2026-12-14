from rest_framework.routers import SimpleRouter

from apps.categories.controllers import CategoryViewSet

app_name = "categories"

router = SimpleRouter()
router.register("categories", CategoryViewSet, basename="category")

urlpatterns = router.urls
