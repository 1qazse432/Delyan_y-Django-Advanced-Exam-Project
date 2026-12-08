from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from core.models import TimeStampedModel


class MaintenanceTicket(TimeStampedModel):
    class Priority(models.TextChoices):
        LOW = "low", "Low"
        MEDIUM = "medium", "Medium"
        HIGH = "high", "High"
        CRITICAL = "critical", "Critical"

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        IN_PROGRESS = "in_progress", "In progress"
        RESOLVED = "resolved", "Resolved"
        CLOSED = "closed", "Closed"

    asset = models.ForeignKey("assets.EnergyAsset", on_delete=models.CASCADE, related_name="tickets")
    title = models.CharField(max_length=140)
    description = models.TextField()
    priority = models.CharField(max_length=10, choices=Priority.choices, default=Priority.MEDIUM)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.OPEN)
    opened_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="opened_tickets")
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_tickets")
    watchers = models.ManyToManyField(settings.AUTH_USER_MODEL, related_name="watched_tickets", blank=True)
    due_date = models.DateField(null=True, blank=True)
    attachment = models.FileField(upload_to="tickets/%Y/%m/", blank=True, null=True)
    resolution_notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]
        permissions = [("assign_maintenanceticket", "Can assign maintenance tickets")]
        indexes = [models.Index(fields=["status", "priority"], name="ticket_status_priority_idx")]

    def clean(self):
        super().clean()
        if self.status == self.Status.RESOLVED and not self.resolution_notes.strip():
            raise ValidationError({"resolution_notes": "Add resolution notes before marking a ticket as resolved."})

    def __str__(self):
        return f"{self.title} — {self.asset.name}"
