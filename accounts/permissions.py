from django.contrib.auth.models import Group, Permission
from django.db.models.signals import post_migrate


def ensure_default_groups(sender, **kwargs):
    """Create two curated groups with intentionally different capabilities."""
    permission_map = {
        "Energy Operators": {
            "assets": ["view_energysite", "add_energysite", "change_energysite", "manage_site_members", "view_energyasset", "add_energyasset", "change_energyasset", "view_assettag"],
            "monitoring": ["view_meterreading", "add_meterreading", "change_meterreading", "view_energyalert", "change_energyalert"],
            "operations": ["view_maintenanceticket", "add_maintenanceticket", "change_maintenanceticket"],
        },
        "Energy Analysts": {
            "assets": ["view_energysite", "view_energyasset", "view_assettag"],
            "monitoring": ["view_meterreading", "view_energyalert"],
            "billing": ["view_energyinvoice", "view_energytariff"],
            "operations": ["view_maintenanceticket"],
        },
    }
    for group_name, app_permissions in permission_map.items():
        group, _ = Group.objects.get_or_create(name=group_name)
        permissions = []
        for app_label, codenames in app_permissions.items():
            permissions.extend(Permission.objects.filter(content_type__app_label=app_label, codename__in=codenames))
        group.permissions.set(permissions)
