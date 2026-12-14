from django.conf import settings
from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

from apps.core.controllers import BrandAssetRedirectController

admin.site.site_header = "J&G Mesa de Ayuda TI"
admin.site.site_title = "J&G Mesa de Ayuda TI"
admin.site.index_title = "Administración"

urlpatterns = [
    path(settings.ADMIN_URL, admin.site.urls),
    path("api/", include("apps.core.urls")),
    path("api/auth/", include("apps.accounts.urls")),
    path("api/", include("apps.accounts.user_urls")),
    path("api/", include("apps.categories.urls")),
    path("favicon.ico", BrandAssetRedirectController.as_view(asset_key="favicon")),
    path("site.webmanifest", BrandAssetRedirectController.as_view(asset_key="manifest")),
    path("", RedirectView.as_view(url="/api/", permanent=False)),
]

handler404 = "apps.core.controllers.not_found_handler"
handler500 = "apps.core.controllers.server_error_handler"
