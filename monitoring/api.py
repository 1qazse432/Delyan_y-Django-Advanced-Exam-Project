from rest_framework import viewsets, permissions
from rest_framework.permissions import SAFE_METHODS
from assets.access import accessible_sites, is_read_only_analyst, can_manage_site
from .models import MeterReading
from .serializers import MeterReadingSerializer


class SiteReadingPermission(permissions.BasePermission):
    """Analysts are read-only; managers control edits to existing readings."""

    def has_permission(self, request, view):
        return request.method in SAFE_METHODS or not is_read_only_analyst(request.user)

    def has_object_permission(self, request, view, obj):
        return request.method in SAFE_METHODS or can_manage_site(request.user, obj.asset.site)


class MeterReadingViewSet(viewsets.ModelViewSet):
    """Authenticated, tenant-scoped CRUD API for meter measurements."""
    serializer_class = MeterReadingSerializer
    permission_classes = [permissions.IsAuthenticated, SiteReadingPermission]

    def get_queryset(self):
        return MeterReading.objects.filter(asset__site__in=accessible_sites(self.request.user)).select_related("asset", "asset__site", "created_by")
