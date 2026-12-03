from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.intelligence.views import (
    AnomalyDetectionResultViewSet,
    BronzeLayerViewSet,
    ConsumptionAnalyticsView,
    DataQualityResultViewSet,
    DistributionEfficiencyView,
    ForecastResultViewSet,
    GoldAggregateViewSet,
    LeakageIncidentViewSet,
    PipelineExecutionViewSet,
    SilverLayerViewSet,
    TriggerAnomalyDetectionView,
    TriggerETLView,
    TriggerForecastView,
)

router = DefaultRouter()
router.register("pipelines/executions", PipelineExecutionViewSet, basename="pipeline-execution")
router.register("pipelines/data-quality", DataQualityResultViewSet, basename="data-quality")
router.register("pipelines/bronze", BronzeLayerViewSet, basename="bronze-layer")
router.register("pipelines/silver", SilverLayerViewSet, basename="silver-layer")
router.register("analytics/gold", GoldAggregateViewSet, basename="gold-aggregate")
router.register("leakage-incidents", LeakageIncidentViewSet, basename="leakage-incident")
router.register("anomalies", AnomalyDetectionResultViewSet, basename="anomaly-result")
router.register("forecasts", ForecastResultViewSet, basename="forecast-result")

urlpatterns = [
    path("pipelines/run-etl/", TriggerETLView.as_view(), name="trigger-etl"),
    path("intelligence/detect-anomalies/", TriggerAnomalyDetectionView.as_view(), name="trigger-anomaly-scan"),
    path("intelligence/generate-forecasts/", TriggerForecastView.as_view(), name="trigger-forecasts"),
    path("analytics/consumption/", ConsumptionAnalyticsView.as_view(), name="analytics-consumption"),
    path("analytics/distribution-efficiency/", DistributionEfficiencyView.as_view(), name="analytics-efficiency"),
    path("", include(router.urls)),
]
