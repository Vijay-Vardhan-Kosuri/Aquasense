from django.urls import include, path
from rest_framework.routers import DefaultRouter

from apps.operations.views import (
    AlertViewSet,
    AuditLogViewSet,
    ComplaintViewSet,
    DashboardSummaryView,
    NotificationViewSet,
    PublicImpactView,
    ReportExportView,
)

router = DefaultRouter()
router.register("alerts", AlertViewSet, basename="alert")
router.register("notifications", NotificationViewSet, basename="notification")
router.register("complaints", ComplaintViewSet, basename="complaint")
router.register("audit-logs", AuditLogViewSet, basename="audit-log")

urlpatterns = [
    path("public/impact/", PublicImpactView.as_view(), name="public-impact"),
    path("dashboard/summary/", DashboardSummaryView.as_view(), name="dashboard-summary"),
    path("reports/export/", ReportExportView.as_view(), name="reports-export"),
    path("", include(router.urls)),
]
