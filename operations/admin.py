from django.contrib import admin
from .models import MaintenanceTicket


@admin.register(MaintenanceTicket)
class MaintenanceTicketAdmin(admin.ModelAdmin):
    list_display = ("title", "asset", "priority", "status", "opened_by", "assigned_to", "due_date")
    list_filter = ("priority", "status")
    search_fields = ("title", "asset__name", "opened_by__username")
    filter_horizontal = ("watchers",)
