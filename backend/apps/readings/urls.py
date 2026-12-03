from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.readings.views import (
    ConsumptionRecordViewSet,
    DataSourceViewSet,
    FileUploadIngestionView,
    IngestionJobViewSet,
    ManualAndApiIngestionView,
    MeterReadingViewSet,
    ReadingTemplateDownloadView,
    SimulatedIoTGeneratorView,
)

router = DefaultRouter()
router.register("data-sources", DataSourceViewSet, basename="data-source")
router.register("ingestion-jobs", IngestionJobViewSet, basename="ingestion-job")
router.register("meter-readings", MeterReadingViewSet, basename="meter-reading")
router.register("consumption-records", ConsumptionRecordViewSet, basename="consumption-record")

urlpatterns = [
    path("readings/ingest/", ManualAndApiIngestionView.as_view(), name="readings-ingest"),
    path("readings/upload/", FileUploadIngestionView.as_view(), name="readings-upload"),
    path("readings/simulate-iot/", SimulatedIoTGeneratorView.as_view(), name="readings-simulate-iot"),
    path("readings/template/", ReadingTemplateDownloadView.as_view(), name="readings-template"),
    path("", include(router.urls)),
]
