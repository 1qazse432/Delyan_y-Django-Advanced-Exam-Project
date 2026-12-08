from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from rest_framework.routers import DefaultRouter
from monitoring.api import MeterReadingViewSet

router = DefaultRouter()
router.register("readings", MeterReadingViewSet, basename="api-reading")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include(router.urls)),
    path("", include("core.urls")),
    path("accounts/", include("accounts.urls")),
    path("energy/", include("assets.urls")),
    path("monitoring/", include("monitoring.urls")),
    path("billing/", include("billing.urls")),
    path("operations/", include("operations.urls")),
]

handler403 = "core.error_handlers.handler403"
handler404 = "core.error_handlers.handler404"
handler500 = "core.error_handlers.handler500"

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
