from rest_framework import permissions, viewsets

from apps.accounts.permissions import RoleRequiredPermission, scope_queryset_for_user
from apps.geography.models import City, DistributionZone, District, Locality, Organization
from apps.geography.serializers import (
    CitySerializer,
    DistributionZoneSerializer,
    DistrictSerializer,
    LocalitySerializer,
    OrganizationSerializer,
)
from apps.operations.audit import record_audit_log


class OrganizationViewSet(viewsets.ModelViewSet):
    queryset = Organization.objects.all()
    serializer_class = OrganizationSerializer
    permission_classes = [RoleRequiredPermission]
    permission_map = {
        "list": "geography.view",
        "retrieve": "geography.view",
        "create": "organizations.manage",
        "update": "organizations.manage",
        "partial_update": "organizations.manage",
        "destroy": "organizations.manage",
    }
    search_fields = ["name", "code"]

    def get_permissions(self):
        if self.action == "list" and self.request.query_params.get("public") == "1":
            return [permissions.AllowAny()]
        return super().get_permissions()

    def get_queryset(self):
        if not self.request.user or not self.request.user.is_authenticated:
            return Organization.objects.filter(is_active=True)
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="id")

    def perform_create(self, serializer):
        obj = serializer.save()
        record_audit_log(self.request.user, "ORG_CREATED", "Organization", obj.id, {"name": obj.name}, organization=obj, request=self.request)


class DistrictViewSet(viewsets.ModelViewSet):
    queryset = District.objects.select_related("organization").all()
    serializer_class = DistrictSerializer
    permission_classes = [RoleRequiredPermission]
    permission_map = {
        "list": "geography.view",
        "retrieve": "geography.view",
        "create": "geography.manage",
        "update": "geography.manage",
        "partial_update": "geography.manage",
        "destroy": "geography.manage",
    }
    filterset_fields = ["organization"]
    search_fields = ["name", "code"]

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="organization")


class CityViewSet(viewsets.ModelViewSet):
    queryset = City.objects.select_related("district", "district__organization").all()
    serializer_class = CitySerializer
    permission_classes = [RoleRequiredPermission]
    permission_map = {
        "list": "geography.view",
        "retrieve": "geography.view",
        "create": "geography.manage",
        "update": "geography.manage",
        "partial_update": "geography.manage",
        "destroy": "geography.manage",
    }
    filterset_fields = ["district"]
    search_fields = ["name", "code"]

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="district__organization")


class DistributionZoneViewSet(viewsets.ModelViewSet):
    queryset = DistributionZone.objects.select_related("organization", "city").all()
    serializer_class = DistributionZoneSerializer
    permission_classes = [RoleRequiredPermission]
    permission_map = {
        "list": "geography.view",
        "retrieve": "geography.view",
        "create": "geography.manage",
        "update": "geography.manage",
        "partial_update": "geography.manage",
        "destroy": "geography.manage",
    }
    filterset_fields = ["organization", "city", "status"]
    search_fields = ["name", "code"]

    def get_permissions(self):
        if self.action == "list" and self.request.query_params.get("public") == "1":
            return [permissions.AllowAny()]
        return super().get_permissions()

    def get_queryset(self):
        if not self.request.user or not self.request.user.is_authenticated:
            return DistributionZone.objects.select_related("organization", "city").all()
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="organization", zone_field="id")


class LocalityViewSet(viewsets.ModelViewSet):
    queryset = Locality.objects.select_related("zone", "zone__organization").all()
    serializer_class = LocalitySerializer
    permission_classes = [RoleRequiredPermission]
    permission_map = {
        "list": "geography.view",
        "retrieve": "geography.view",
        "create": "geography.manage",
        "update": "geography.manage",
        "partial_update": "geography.manage",
        "destroy": "geography.manage",
    }
    filterset_fields = ["zone", "availability_status", "supply_schedule"]
    search_fields = ["name", "code", "postal_code"]

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="zone__organization", zone_field="zone")
