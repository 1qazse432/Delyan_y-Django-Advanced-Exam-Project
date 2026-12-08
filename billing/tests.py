from datetime import date
from decimal import Decimal
from django.test import TestCase
from .models import EnergyInvoice, EnergyTariff
from .forms import InvoiceForm, TariffForm
from assets.models import EnergySite
from accounts.models import User


class BillingDomainTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="billing", email="billing@example.com", password="GridStrong!2026")
        self.site = EnergySite.objects.create(owner=self.user, name="Billing Site", address="2 Power Way", city="Sofia", capacity_kw=250)

    def test_invoice_calculates_total_on_save(self):
        invoice = EnergyInvoice.objects.create(
            site=self.site, period_start=date(2026, 1, 1), period_end=date(2026, 1, 31),
            consumed_kwh=Decimal("125.500"), unit_rate=Decimal("0.2450"), created_by=self.user,
        )
        self.assertEqual(invoice.total_amount, Decimal("30.75"))

    def test_invoice_form_rejects_reversed_period(self):
        form = InvoiceForm(data={
            "site": self.site.pk, "period_start": "2026-02-01", "period_end": "2026-01-31",
            "consumed_kwh": "10", "unit_rate": "0.2", "status": "draft",
        }, user=self.user)
        self.assertFalse(form.is_valid())
        self.assertIn("period_end", form.errors)

    def test_tariff_form_rejects_reversed_effective_dates(self):
        form = TariffForm(data={
            "site": self.site.pk, "name": "Peak", "rate_per_kwh": "0.20",
            "effective_from": "2026-03-01", "effective_until": "2026-02-01",
        }, user=self.user)
        self.assertFalse(form.is_valid())
        self.assertIn("effective_until", form.errors)
