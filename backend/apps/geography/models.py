from django.db import models


class Organization(models.Model):
    class OrgType(models.TextChoices):
        MUNICIPAL_AUTHORITY = "municipal_authority", "Municipal Water Authority"
        PRIVATE_UTILITY = "private_utility", "Private Distribution Utility"
        COMMUNITY_BOARD = "community_board", "Residential Community Water Board"

    name = models.CharField(max_length=150, unique=True)
    code = models.CharField(max_length=32, unique=True, db_index=True)
    org_type = models.CharField(max_length=32, choices=OrgType.choices, default=OrgType.MUNICIPAL_AUTHORITY)
    contact_email = models.EmailField(blank=True, default="")
    contact_phone = models.CharField(max_length=30, blank=True, default="")
    headquarters_address = models.CharField(max_length=255, blank=True, default="")
    is_active = models.BooleanField(default=True, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.code})"


class District(models.Model):
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="districts")
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=32, db_index=True)
    state_region = models.CharField(max_length=120, blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("organization", "code")
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.organization.code})"


class City(models.Model):
    district = models.ForeignKey(District, on_delete=models.CASCADE, related_name="cities")
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=32, db_index=True)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, default=17.385044)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, default=78.486671)
    population = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("district", "code")
        ordering = ["name"]

    def __str__(self):
        return f"{self.name}, {self.district.name}"


class DistributionZone(models.Model):
    class ZoneStatus(models.TextChoices):
        NORMAL = "normal", "Normal Supply"
        RESTRICTED = "restricted", "Restricted / Scheduled"
        ALERT = "alert", "High Loss Alert"

    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name="zones")
    city = models.ForeignKey(City, on_delete=models.CASCADE, related_name="zones")
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=32, unique=True, db_index=True)
    target_pressure_bar = models.DecimalField(max_digits=5, decimal_places=2, default=3.20)
    daily_supply_target_liters = models.BigIntegerField(default=500000)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, default=17.385044)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, default=78.486671)
    status = models.CharField(max_length=24, choices=ZoneStatus.choices, default=ZoneStatus.NORMAL)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} [{self.code}]"


class Locality(models.Model):
    class SupplySchedule(models.TextChoices):
        CONTINUOUS = "continuous", "24x7 Continuous"
        MORNING_EVENING = "morning_evening", "Morning & Evening (6-9 AM, 5-8 PM)"
        MORNING_ONLY = "morning_only", "Morning Window (5-9 AM)"
        ALTERNATE_DAY = "alternate_day", "Alternate Day Supply"

    zone = models.ForeignKey(DistributionZone, on_delete=models.CASCADE, related_name="localities")
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=32, unique=True, db_index=True)
    postal_code = models.CharField(max_length=20, blank=True, default="")
    latitude = models.DecimalField(max_digits=9, decimal_places=6, default=17.385044)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, default=78.486671)
    supply_schedule = models.CharField(max_length=32, choices=SupplySchedule.choices, default=SupplySchedule.MORNING_EVENING)
    supply_window_description = models.CharField(max_length=160, default="06:00–09:00 & 17:00–20:00 Daily")
    availability_status = models.CharField(max_length=32, default="adequate", db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Localities"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.zone.code})"
