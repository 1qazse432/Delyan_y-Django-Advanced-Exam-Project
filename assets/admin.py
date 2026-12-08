from django.contrib import admin
from .models import EnergySite, SiteMembership, EnergyAsset, AssetTag


class SiteMembershipInline(admin.TabularInline):
    model = SiteMembership
    extra = 0


@admin.register(EnergySite)
class EnergySiteAdmin(admin.ModelAdmin):
    list_display = ("name", "owner", "city", "country", "capacity_kw", "is_active")
    list_filter = ("is_active", "country")
    search_fields = ("name", "city", "owner__username")
    prepopulated_fields = {"slug": ("name",)}
    inlines = [SiteMembershipInline]


@admin.register(EnergyAsset)
class EnergyAssetAdmin(admin.ModelAdmin):
    list_display = ("name", "site", "asset_type", "serial_number", "status", "rated_power_kw")
    list_filter = ("asset_type", "status")
    search_fields = ("name", "serial_number", "site__name")
    filter_horizontal = ("tags",)


@admin.register(AssetTag)
class AssetTagAdmin(admin.ModelAdmin):
    list_display = ("name", "color")
    search_fields = ("name",)
