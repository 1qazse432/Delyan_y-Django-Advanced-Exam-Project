from django.db import migrations, models
import django.core.validators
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
            name="MeterReading",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("recorded_at", models.DateTimeField()),
                ("energy_kwh", models.DecimalField(decimal_places=3, max_digits=12, validators=[django.core.validators.MinValueValidator(0)])),
                ("voltage_v", models.DecimalField(decimal_places=2, max_digits=8, validators=[django.core.validators.MinValueValidator(0)])),
                ("current_a", models.DecimalField(decimal_places=2, max_digits=8, validators=[django.core.validators.MinValueValidator(0)])),
                ("power_factor", models.DecimalField(decimal_places=3, max_digits=4, validators=[django.core.validators.MinValueValidator(0)])),
                ("notes", models.CharField(blank=True, max_length=240)),
                ("asset", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="readings", to="assets.energyasset")),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="meter_readings", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-recorded_at"]},
        ),
        migrations.AddConstraint(
            model_name="meterreading",
            constraint=models.UniqueConstraint(fields=("asset", "recorded_at"), name="unique_asset_reading_time"),
        ),
        migrations.AddIndex(model_name="meterreading", index=models.Index(fields=["asset", "-recorded_at"], name="reading_asset_recorded_idx")),
        migrations.CreateModel(
            name="EnergyAlert",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("severity", models.CharField(choices=[("info", "Information"), ("warning", "Warning"), ("critical", "Critical")], default="warning", max_length=12)),
                ("title", models.CharField(max_length=140)),
                ("description", models.TextField()),
                ("is_acknowledged", models.BooleanField(default=False)),
                ("acknowledged_at", models.DateTimeField(blank=True, null=True)),
                ("acknowledged_by", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="acknowledged_alerts", to=settings.AUTH_USER_MODEL)),
                ("asset", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="alerts", to="assets.energyasset")),
                ("reading", models.OneToOneField(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, related_name="alert", to="monitoring.meterreading")),
            ],
            options={"ordering": ["is_acknowledged", "-created_at"]},
        ),
    ]
