from rest_framework import serializers

from apps.operations.models import Alert, AuditLog, Complaint, Notification


class AlertSerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source="zone.name", read_only=True, default="")
    locality_name = serializers.CharField(source="locality.name", read_only=True, default="")
    assigned_authority_name = serializers.CharField(source="assigned_authority.full_name", read_only=True, default="")

    class Meta:
        model = Alert
        fields = [
            "id", "organization", "zone", "zone_name", "locality", "locality_name",
            "assigned_authority", "assigned_authority_name", "alert_code",
            "severity", "category", "location_label", "description",
            "is_acknowledged", "acknowledged_by", "acknowledged_at",
            "is_resolved", "resolved_at", "escalation_history", "created_at",
        ]


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ["id", "recipient", "alert", "title", "message", "channel", "is_read", "created_at"]


class ComplaintSerializer(serializers.ModelSerializer):
    zone_name = serializers.CharField(source="zone.name", read_only=True)
    locality_name = serializers.CharField(source="locality.name", read_only=True)
    submitted_by_name = serializers.CharField(source="submitted_by.full_name", read_only=True)
    assigned_to_name = serializers.CharField(source="assigned_to.full_name", read_only=True, default="")

    class Meta:
        model = Complaint
        fields = [
            "id", "organization", "zone", "zone_name", "locality", "locality_name",
            "household", "meter", "submitted_by", "submitted_by_name",
            "assigned_to", "assigned_to_name", "ticket_number", "category",
            "subject", "description", "status", "investigation_notes",
            "resolution_notes", "history", "created_at", "updated_at",
        ]
        read_only_fields = ["submitted_by", "ticket_number", "history", "organization", "zone"]
        extra_kwargs = {"locality": {"required": False}}


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = [
            "id", "actor", "actor_email", "actor_role", "organization",
            "action", "resource_type", "resource_id", "details", "ip_address", "created_at",
        ]
