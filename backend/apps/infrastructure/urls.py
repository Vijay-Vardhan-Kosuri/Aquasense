from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.infrastructure.views import (
    HouseholdViewSet,
    InfrastructureMapView,
    MaintenanceRecordViewSet,
    PipelineInspectionViewSet,
    PipelineViewSet,
    PumpingStationViewSet,
    ReservoirViewSet,
    StorageTankViewSet,
    WaterMeterViewSet,
    WaterSupplyRecordViewSet,
    WorkOrderViewSet,
)

router = DefaultRouter()
router.register("reservoirs", ReservoirViewSet, basename="reservoir")
router.register("storage-tanks", StorageTankViewSet, basename="storage-tank")
router.register("pumping-stations", PumpingStationViewSet, basename="pumping-station")
router.register("pipelines", PipelineViewSet, basename="pipeline")
router.register("households", HouseholdViewSet, basename="household")
router.register("meters", WaterMeterViewSet, basename="meter")
router.register("supply-records", WaterSupplyRecordViewSet, basename="supply-record")
router.register("inspections", PipelineInspectionViewSet, basename="inspection")
router.register("work-orders", WorkOrderViewSet, basename="work-order")
router.register("maintenance", MaintenanceRecordViewSet, basename="maintenance")

urlpatterns = [
    path("infrastructure/map/", InfrastructureMapView.as_view(), name="infrastructure-map"),
    path("", include(router.urls)),
]
