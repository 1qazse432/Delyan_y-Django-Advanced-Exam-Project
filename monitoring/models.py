from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from core.models import TimeStampedModel


class MeterReading(TimeStampedModel):
    asset = models.ForeignKey("assets.EnergyAsset", on_delete=models.CASCADE, related_name="readings")
    recorded_at = models.DateTimeField()
    energy_kwh = models.DecimalField(max_digits=12, decimal_places=3, validators=[MinValueValidator(0)])
    voltage_v = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(0)])
    current_a = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(0)])
    power_factor = models.DecimalField(max_digits=4, decimal_places=3, validators=[MinValueValidator(0)])
    notes = models.CharField(max_length=240, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="meter_readings")

    class Meta:
        ordering = ["-recorded_at"]
        constraints = [models.UniqueConstraint(fields=["asset", "recorded_at"], name="unique_asset_reading_time")]
        indexes = [models.Index(fields=["asset", "-recorded_at"], name="reading_asset_recorded_idx")]

    def clean(self):
        super().clean()
        errors = {}
        if self.power_factor is not None and not 0 <= self.power_factor <= 1:
            errors["power_factor"] = "Power factor must be between 0 and 1."
        if self.voltage_v is not None and self.voltage_v > 1000:
            errors["voltage_v"] = "Voltage must be below 1,000 V."
        if errors:
            raise ValidationError(errors)

    def __str__(self):
        return f"{self.asset.name}: {self.energy_kwh} kWh at {self.recorded_at:%Y-%m-%d %H:%M}"


class EnergyAlert(TimeStampedModel):
    class Severity(models.TextChoices):
        INFO = "info", "Information"
        WARNING = "warning", "Warning"
        CRITICAL = "critical", "Critical"

    asset = models.ForeignKey("assets.EnergyAsset", on_delete=models.CASCADE, related_name="alerts")
    reading = models.OneToOneField(MeterReading, on_delete=models.CASCADE, null=True, blank=True, related_name="alert")
    severity = models.CharField(max_length=12, choices=Severity.choices, default=Severity.WARNING)
    title = models.CharField(max_length=140)
    description = models.TextField()
    is_acknowledged = models.BooleanField(default=False)
    acknowledged_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="acknowledged_alerts")
    acknowledged_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["is_acknowledged", "-created_at"]

    def __str__(self):
        return f"{self.get_severity_display()}: {self.title}"
