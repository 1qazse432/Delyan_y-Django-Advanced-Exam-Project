from django.contrib import admin
from .models import MeterReading, EnergyAlert


@admin.register(MeterReading)
class MeterReadingAdmin(admin.ModelAdmin):
    list_display = ("asset", "recorded_at", "energy_kwh", "voltage_v", "power_factor", "created_by")
    list_filter = ("recorded_at", "asset__site")
    search_fields = ("asset__name", "asset__serial_number", "created_by__username")
    date_hierarchy = "recorded_at"


@admin.register(EnergyAlert)
class EnergyAlertAdmin(admin.ModelAdmin):
    list_display = ("title", "asset", "severity", "is_acknowledged", "created_at")
    list_filter = ("severity", "is_acknowledged")
    search_fields = ("title", "asset__name")
