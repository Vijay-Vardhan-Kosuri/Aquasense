from rest_framework import serializers

from apps.geography.models import City, DistributionZone, District, Locality, Organization


class OrganizationSerializer(serializers.ModelSerializer):
    zones_count = serializers.IntegerField(source="zones.count", read_only=True)

    class Meta:
        model = Organization
        fields = [
            "id",
            "name",
            "code",
            "org_type",
            "contact_email",
            "contact_phone",
            "headquarters_address",
            "is_active",
            "zones_count",
            "created_at",
        ]


class DistrictSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source="organization.name", read_only=True)

    class Meta:
        model = District
        fields = ["id", "organization", "organization_name", "name", "code", "state_region", "created_at"]


class CitySerializer(serializers.ModelSerializer):
    district_name = serializers.CharField(source="district.name", read_only=True)

    class Meta:
        model = City
        fields = ["id", "district", "district_name", "name", "code", "latitude", "longitude", "population", "created_at"]


class DistributionZoneSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source="organization.name", read_only=True)
    city_name = serializers.CharField(source="city.name", read_only=True)
    localities_count = serializers.IntegerField(source="localities.count", read_only=True)

    class Meta:
        model = DistributionZone
        fields = [
            "id",
            "organization",
            "organization_name",
            "city",
            "city_name",
            "name",
            "code",
            "target_pressure_bar",
            "daily_supply_target_liters",
            "latitude",
            "longitude",
            "status",
            "localities_count",
            "created_at",
        ]


class LocalitySerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source="zone.name", read_only=True)
    zone_code = serializers.CharField(source="zone.code", read_only=True)
    households_count = serializers.IntegerField(source="households.count", read_only=True)

    class Meta:
        model = Locality
        fields = [
            "id",
            "zone",
            "zone_name",
            "zone_code",
            "name",
            "code",
            "postal_code",
            "latitude",
            "longitude",
            "supply_schedule",
            "supply_window_description",
            "availability_status",
            "households_count",
            "created_at",
        ]
