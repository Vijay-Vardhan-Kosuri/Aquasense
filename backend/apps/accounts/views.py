from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import Permission, Role, RoleCode, User
from apps.accounts.permissions import RoleRequiredPermission, scope_queryset_for_user
from apps.accounts.serializers import (
    LoginSerializer,
    PermissionSerializer,
    ResidentRegisterSerializer,
    RoleSerializer,
    UserCreateUpdateSerializer,
    UserSerializer,
)
from apps.operations.audit import record_audit_log


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        user = User.objects.get(email=data["user"]["email"])
        record_audit_log(user, "USER_LOGIN", "User", user.id, {"role": user.role_code}, request=request)
        return Response(data, status=status.HTTP_200_OK)


class RegisterResidentView(APIView):
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ResidentRegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        refresh = RefreshToken.for_user(user)
        record_audit_log(user, "RESIDENT_REGISTER", "User", user.id, {"email": user.email}, request=request)
        return Response(
            {
                "access": str(refresh.access_token),
                "refresh": str(refresh),
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


class MeView(APIView):
    def get(self, request):
        return Response(UserSerializer(request.user).data)

    def patch(self, request):
        allowed_fields = {"full_name", "phone_number"}
        payload = {k: v for k, v in request.data.items() if k in allowed_fields}
        for k, v in payload.items():
            setattr(request.user, k, v)
        request.user.save(update_fields=list(payload.keys()) + ["updated_at"])
        record_audit_log(request.user, "PROFILE_UPDATE", "User", request.user.id, payload, request=request)
        return Response(UserSerializer(request.user).data)


class LogoutView(APIView):
    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            try:
                token = RefreshToken(refresh_token)
                token.blacklist()
            except Exception:
                pass
        record_audit_log(request.user, "USER_LOGOUT", "User", request.user.id, request=request)
        return Response({"detail": "Logged out successfully."})


class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.select_related("organization", "assigned_zone").all()
    permission_classes = [RoleRequiredPermission]
    allowed_roles = [RoleCode.SUPER_ADMIN, RoleCode.WATER_AUTHORITY_ADMIN, RoleCode.ZONE_MANAGER]
    search_fields = ["email", "full_name", "role_code"]
    filterset_fields = ["role_code", "is_active", "organization", "assigned_zone"]

    def get_serializer_class(self):
        if self.action in ("create", "update", "partial_update"):
            return UserCreateUpdateSerializer
        return UserSerializer

    def get_queryset(self):
        return scope_queryset_for_user(super().get_queryset(), self.request.user, org_field="organization", zone_field="assigned_zone")

    def perform_create(self, serializer):
        actor = self.request.user
        role_code = serializer.validated_data.get("role_code")
        if actor.role_code != RoleCode.SUPER_ADMIN:
            if role_code in (RoleCode.SUPER_ADMIN, RoleCode.WATER_AUTHORITY_ADMIN):
                from rest_framework.exceptions import PermissionDenied
                raise PermissionDenied("Only Super Admin can provision Super Admin or Water Authority Admin accounts.")
            user = serializer.save(organization=actor.organization)
        else:
            user = serializer.save()
        record_audit_log(actor, "USER_CREATED", "User", user.id, {"email": user.email, "role_code": user.role_code}, request=self.request)

    def perform_update(self, serializer):
        user = serializer.save()
        record_audit_log(self.request.user, "USER_UPDATED", "User", user.id, {"role_code": user.role_code, "is_active": user.is_active}, request=self.request)

    def perform_destroy(self, instance):
        if self.request.user.role_code != RoleCode.SUPER_ADMIN:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Only Super Admin can delete user accounts.")
        uid = instance.id
        email = instance.email
        instance.delete()
        record_audit_log(self.request.user, "USER_DELETED", "User", uid, {"email": email}, request=self.request)

    @action(detail=True, methods=["post"])
    def toggle_active(self, request, pk=None):
        user = self.get_object()
        if user.id == request.user.id:
            return Response({"detail": "Cannot deactivate your own active session."}, status=status.HTTP_400_BAD_REQUEST)
        user.is_active = not user.is_active
        user.save(update_fields=["is_active", "updated_at"])
        record_audit_log(request.user, "USER_STATUS_TOGGLED", "User", user.id, {"is_active": user.is_active}, request=request)
        return Response(UserSerializer(user).data)


class RoleViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Role.objects.prefetch_related("role_permissions__permission").all()
    serializer_class = RoleSerializer
    permission_classes = [RoleRequiredPermission]
    pagination_class = None


class PermissionViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [RoleRequiredPermission]
    allowed_roles = [RoleCode.SUPER_ADMIN, RoleCode.AUDITOR]
    pagination_class = None
