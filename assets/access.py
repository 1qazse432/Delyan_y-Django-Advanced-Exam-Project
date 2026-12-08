from django.db.models import Q
from .models import EnergySite


def is_read_only_analyst(user):
    """Return True for non-superusers assigned to the read-only analyst group."""
    if not user.is_authenticated or user.is_superuser:
        return False
    return getattr(user, "role", "") == "analyst" or user.groups.filter(name="Energy Analysts").exists()


def accessible_sites(user):
    if not user.is_authenticated:
        return EnergySite.objects.none()
    if user.is_superuser:
        return EnergySite.objects.all()
    return EnergySite.objects.filter(Q(owner=user) | Q(members=user)).distinct()


def can_contribute_site(user, site):
    """Operators and managers may submit readings and maintenance work."""
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    if is_read_only_analyst(user):
        return False
    if site.owner_id == user.pk:
        return True
    return site.memberships.filter(user=user, role__in=["manager", "operator"]).exists()


def can_manage_site(user, site):
    """Only owners and site managers can modify site and asset configuration."""
    if not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    if is_read_only_analyst(user):
        return False
    return site.owner_id == user.pk or site.memberships.filter(user=user, role="manager").exists()
