from django.contrib import admin
from django.http import JsonResponse
from django.urls import include, path


def health_check(request):
    return JsonResponse({"status": "ok", "service": "AquaSense Intelligence API", "version": "1.0.0"})


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/health/", health_check, name="api-health"),
    path("api/v1/", include("apps.accounts.urls")),
    path("api/v1/", include("apps.geography.urls")),
    path("api/v1/", include("apps.infrastructure.urls")),
    path("api/v1/", include("apps.readings.urls")),
    path("api/v1/", include("apps.intelligence.urls")),
    path("api/v1/", include("apps.operations.urls")),
]
