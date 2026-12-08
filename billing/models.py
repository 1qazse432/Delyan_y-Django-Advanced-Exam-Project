from decimal import Decimal
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from core.models import TimeStampedModel


class EnergyTariff(TimeStampedModel):
    site = models.ForeignKey("assets.EnergySite", on_delete=models.CASCADE, related_name="tariffs")
    name = models.CharField(max_length=100)
    rate_per_kwh = models.DecimalField(max_digits=9, decimal_places=4, validators=[MinValueValidator(Decimal("0.0001"))])
    effective_from = models.DateField()
    effective_until = models.DateField(null=True, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_tariffs")

    class Meta:
        ordering = ["-effective_from", "name"]
        constraints = [models.UniqueConstraint(fields=["site", "name", "effective_from"], name="unique_site_tariff_date")]

    def clean(self):
        super().clean()
        if self.effective_until and self.effective_from and self.effective_until < self.effective_from:
            raise ValidationError({"effective_until": "End date must be on or after the effective date."})

    def __str__(self):
        return f"{self.site.name} — {self.name}"


class EnergyInvoice(TimeStampedModel):
    class Status(models.TextChoices):
        DRAFT = "draft", "Draft"
        ISSUED = "issued", "Issued"
        PAID = "paid", "Paid"
        OVERDUE = "overdue", "Overdue"

    site = models.ForeignKey("assets.EnergySite", on_delete=models.PROTECT, related_name="invoices")
    period_start = models.DateField()
    period_end = models.DateField()
    consumed_kwh = models.DecimalField(max_digits=12, decimal_places=3, validators=[MinValueValidator(0)])
    unit_rate = models.DecimalField(max_digits=9, decimal_places=4, validators=[MinValueValidator(Decimal("0.0001"))])
    total_amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    status = models.CharField(max_length=12, choices=Status.choices, default=Status.DRAFT)
    due_date = models.DateField(null=True, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="created_invoices")

    class Meta:
        ordering = ["-period_end", "site__name"]
        constraints = [models.UniqueConstraint(fields=["site", "period_start", "period_end"], name="unique_site_invoice_period")]

    def clean(self):
        super().clean()
        if self.period_start and self.period_end and self.period_end < self.period_start:
            raise ValidationError({"period_end": "Invoice period end must be on or after the start date."})

    def save(self, *args, **kwargs):
        self.total_amount = (self.consumed_kwh * self.unit_rate).quantize(Decimal("0.01"))
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Invoice {self.pk or 'new'} — {self.site.name}"
