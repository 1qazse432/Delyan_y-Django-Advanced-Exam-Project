from django.contrib import admin
from .models import EnergyTariff, EnergyInvoice


@admin.register(EnergyTariff)
class EnergyTariffAdmin(admin.ModelAdmin):
    list_display = ("name", "site", "rate_per_kwh", "effective_from", "effective_until")
    list_filter = ("site", "effective_from")


@admin.register(EnergyInvoice)
class EnergyInvoiceAdmin(admin.ModelAdmin):
    list_display = ("id", "site", "period_start", "period_end", "total_amount", "status")
    list_filter = ("status", "site")
    date_hierarchy = "period_end"
