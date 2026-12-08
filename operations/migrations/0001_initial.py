from django.db import migrations, models
import django.db.models.deletion
from django.conf import settings


class Migration(migrations.Migration):
    initial = True
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("assets", "0001_initial"),
    ]
    operations = [
        migrations.CreateModel(
            name="MaintenanceTicket",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("title", models.CharField(max_length=140)),
                ("description", models.TextField()),
                ("priority", models.CharField(choices=[("low", "Low"), ("medium", "Medium"), ("high", "High"), ("critical", "Critical")], default="medium", max_length=10)),
                ("status", models.CharField(choices=[("open", "Open"), ("in_progress", "In progress"), ("resolved", "Resolved"), ("closed", "Closed")], default="open", max_length=16)),
                ("due_date", models.DateField(blank=True, null=True)),
                ("attachment", models.FileField(blank=True, null=True, upload_to="tickets/%Y/%m/")),
                ("resolution_notes", models.TextField(blank=True)),
                ("assigned_to", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="assigned_tickets", to=settings.AUTH_USER_MODEL)),
                ("asset", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="tickets", to="assets.energyasset")),
                ("opened_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="opened_tickets", to=settings.AUTH_USER_MODEL)),
                ("watchers", models.ManyToManyField(blank=True, related_name="watched_tickets", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-created_at"], "permissions": [("assign_maintenanceticket", "Can assign maintenance tickets")]},
        ),
        migrations.AddIndex(model_name="maintenanceticket", index=models.Index(fields=["status", "priority"], name="ticket_status_priority_idx")),
    ]
