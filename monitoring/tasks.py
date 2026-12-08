from celery import shared_task
from django.utils import timezone
from .models import MeterReading, EnergyAlert


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_kwargs={"max_retries": 3})
def evaluate_meter_reading(self, reading_id):
    """Evaluate a reading and persist a single actionable grid-quality alert."""
    reading = MeterReading.objects.select_related("asset", "asset__site").get(pk=reading_id)
    reasons = []
    severity = EnergyAlert.Severity.WARNING
    if reading.voltage_v < 207 or reading.voltage_v > 253:
        severity = EnergyAlert.Severity.CRITICAL
        reasons.append(f"Voltage {reading.voltage_v} V is outside the 207–253 V operating band.")
    if reading.power_factor < 0.85:
        reasons.append(f"Power factor {reading.power_factor} is below the recommended 0.85 threshold.")
    if not reasons:
        return {"reading_id": reading_id, "alert_created": False}
    alert, created = EnergyAlert.objects.get_or_create(
        reading=reading,
        defaults={
            "asset": reading.asset,
            "severity": severity,
            "title": "Power quality threshold exceeded",
            "description": " ".join(reasons),
        },
    )
    return {"reading_id": reading_id, "alert_id": alert.pk, "alert_created": created}


@shared_task
def create_daily_operations_digest():
    """Return a compact daily monitoring digest; suitable for a Celery beat schedule."""
    from django.db.models import Count
    today = timezone.localdate()
    unresolved = EnergyAlert.objects.filter(is_acknowledged=False)
    return {
        "date": today.isoformat(),
        "open_alerts": unresolved.count(),
        "critical_alerts": unresolved.filter(severity=EnergyAlert.Severity.CRITICAL).count(),
        "assets_with_alerts": unresolved.values("asset_id").distinct().count(),
    }
