from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.geography.views import (
    CityViewSet,
    DistributionZoneViewSet,
    DistrictViewSet,
    LocalityViewSet,
    OrganizationViewSet,
)

router = DefaultRouter()
router.register("organizations", OrganizationViewSet, basename="organization")
router.register("districts", DistrictViewSet, basename="district")
router.register("cities", CityViewSet, basename="city")
router.register("zones", DistributionZoneViewSet, basename="zone")
router.register("localities", LocalityViewSet, basename="locality")

urlpatterns = [
    path("", include(router.urls)),
]
