from src.core._shared.infrastructure.auth.jwt_auth_service import JwtAuthService
from rest_framework.permissions import BasePermission


class IsAuthenticated(BasePermission):
    def has_permission(self, request, view):
        return JwtAuthService(request.headers.get('Authorization', '')).is_authenticated()


class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return JwtAuthService(request.headers.get('Authorization', '')).has_role('admin')
