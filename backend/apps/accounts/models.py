from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models

from apps.geography.models import DistributionZone, Organization


class RoleCode(models.TextChoices):
    SUPER_ADMIN = "super_admin", "Super Admin"
    WATER_AUTHORITY_ADMIN = "water_authority_admin", "Water Authority Administrator"
    ZONE_MANAGER = "zone_manager", "Zone Manager"
    FIELD_ENGINEER = "field_engineer", "Field Engineer"
    FIELD_TECHNICIAN = "field_technician", "Field Technician"
    DATA_ANALYST = "data_analyst", "Data Analyst"
    RESIDENT = "resident", "Resident / Household User"
    AUDITOR = "auditor", "Auditor / Read-Only Inspector"


class UserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email address is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("role_code", RoleCode.SUPER_ADMIN)
        return self.create_user(email, password, **extra_fields)


class Role(models.Model):
    code = models.CharField(max_length=40, unique=True, choices=RoleCode.choices)
    name = models.CharField(max_length=100)
    hierarchy_level = models.PositiveSmallIntegerField(default=10)
    description = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["hierarchy_level", "name"]

    def __str__(self):
        return f"{self.name} ({self.code})"


class Permission(models.Model):
    code = models.CharField(max_length=80, unique=True, db_index=True)
    module = models.CharField(max_length=50, db_index=True)
    name = models.CharField(max_length=120)
    description = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["module", "code"]

    def __str__(self):
        return self.code


class RolePermission(models.Model):
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_permissions")
    permission = models.ForeignKey(Permission, on_delete=models.CASCADE, related_name="permission_roles")

    class Meta:
        unique_together = ("role", "permission")


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField(unique=True, db_index=True)
    full_name = models.CharField(max_length=150)
    phone_number = models.CharField(max_length=30, blank=True, default="")
    role_code = models.CharField(max_length=40, choices=RoleCode.choices, default=RoleCode.RESIDENT, db_index=True)
    organization = models.ForeignKey(
        Organization,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="users",
    )
    assigned_zone = models.ForeignKey(
        DistributionZone,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_users",
    )
    is_active = models.BooleanField(default=True, db_index=True)
    is_staff = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        ordering = ["full_name", "email"]

    def __str__(self):
        return f"{self.full_name} <{self.email}> [{self.role_code}]"

    @property
    def effective_permissions(self):
        if self.role_code == RoleCode.SUPER_ADMIN or self.is_superuser:
            return list(Permission.objects.values_list("code", flat=True))
        return list(
            Permission.objects.filter(
                permission_roles__role__code=self.role_code
            ).values_list("code", flat=True).distinct()
        )


class UserRole(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_roles")
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="role_users")
    assigned_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="roles_granted",
    )
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ("user", "role")
