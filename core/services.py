from decimal import Decimal
from django.db.models import Avg, Sum


class EnergyInsightService:
    """Encapsulates domain calculations used by dashboard and reporting views."""

    @staticmethod
    def consumption_summary(readings):
        values = readings.aggregate(total=Sum("energy_kwh"), average_voltage=Avg("voltage_v"))
        return {
            "total_kwh": values["total"] or Decimal("0.00"),
            "average_voltage": values["average_voltage"],
            "reading_count": readings.count(),
        }

    @staticmethod
    def estimate_cost(consumption_kwh, rate_per_kwh):
        return (Decimal(consumption_kwh) * Decimal(rate_per_kwh)).quantize(Decimal("0.01"))
