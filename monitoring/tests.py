from datetime import timedelta
from decimal import Decimal
from django.test import TestCase
from django.contrib.auth.models import Group
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient
from assets.models import EnergySite, EnergyAsset, SiteMembership
from accounts.models import User
from .forms import MeterReadingForm
from .models import MeterReading, EnergyAlert
from .tasks import evaluate_meter_reading


class MonitoringWorkflowTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="operator", email="operator@example.com", password="GridStrong!2026")
        self.other = User.objects.create_user(username="outsider", email="other@example.com", password="GridStrong!2026")
        self.site = EnergySite.objects.create(owner=self.user, name="Metering Site", address="1 Power Way", city="Sofia", capacity_kw=100)
        self.asset = EnergyAsset.objects.create(site=self.site, name="Smart Meter", serial_number="SM-100", installed_on=timezone.localdate(), rated_power_kw=25)

    def test_meter_form_rejects_power_factor_above_one(self):
        form = MeterReadingForm(data={
            "recorded_at": timezone.now().strftime("%Y-%m-%dT%H:%M"), "energy_kwh": "12.0", "voltage_v": "230",
            "current_a": "5", "power_factor": "1.2", "notes": "",
        }, asset=self.asset, user=self.user)
        self.assertFalse(form.is_valid())
        self.assertIn("power_factor", form.errors)

    def test_meter_form_rejects_future_timestamp(self):
        future = (timezone.now() + timedelta(days=1)).strftime("%Y-%m-%dT%H:%M")
        form = MeterReadingForm(data={
            "recorded_at": future, "energy_kwh": "12.0", "voltage_v": "230", "current_a": "5", "power_factor": "0.95",
        }, asset=self.asset, user=self.user)
        self.assertFalse(form.is_valid())
        self.assertIn("recorded_at", form.errors)

    def test_task_creates_critical_voltage_alert(self):
        reading = MeterReading.objects.create(
            asset=self.asset, created_by=self.user, recorded_at=timezone.now(), energy_kwh=Decimal("12.500"),
            voltage_v=Decimal("198.00"), current_a=Decimal("5.00"), power_factor=Decimal("0.920"),
        )
        result = evaluate_meter_reading.run(reading.pk)
        self.assertTrue(result["alert_created"])
        alert = EnergyAlert.objects.get(reading=reading)
        self.assertEqual(alert.severity, EnergyAlert.Severity.CRITICAL)

    def test_task_creates_warning_for_low_power_factor(self):
        reading = MeterReading.objects.create(
            asset=self.asset, created_by=self.user, recorded_at=timezone.now(), energy_kwh=Decimal("8.000"),
            voltage_v=Decimal("230.00"), current_a=Decimal("4.00"), power_factor=Decimal("0.700"),
        )
        evaluate_meter_reading.run(reading.pk)
        self.assertEqual(EnergyAlert.objects.get(reading=reading).severity, EnergyAlert.Severity.WARNING)

    def test_api_requires_authentication(self):
        client = APIClient()
        response = client.get("/api/v1/readings/")
        self.assertIn(response.status_code, (401, 403))

    def test_api_lists_only_accessible_site_readings(self):
        reading = MeterReading.objects.create(
            asset=self.asset, created_by=self.user, recorded_at=timezone.now(), energy_kwh=Decimal("2.000"),
            voltage_v=Decimal("230.00"), current_a=Decimal("1.00"), power_factor=Decimal("0.980"),
        )
        client = APIClient()
        client.force_authenticate(self.other)
        response = client.get("/api/v1/readings/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["count"], 0)

    def test_analyst_can_read_but_cannot_create_api_readings(self):
        analyst_group, _ = Group.objects.get_or_create(name="Energy Analysts")
        self.user.groups.add(analyst_group)
        client = APIClient()
        client.force_authenticate(self.user)
        read_response = client.get("/api/v1/readings/")
        self.assertEqual(read_response.status_code, 200)
        write_response = client.post("/api/v1/readings/", {
            "asset": self.asset.pk,
            "recorded_at": timezone.now().isoformat(),
            "energy_kwh": "1.000",
            "voltage_v": "230.00",
            "current_a": "1.00",
            "power_factor": "0.950",
        }, format="json")
        self.assertEqual(write_response.status_code, 403)

    def test_site_operator_can_open_reading_form(self):
        operator = User.objects.create_user(username="site-operator", email="site-operator@example.com", password="GridStrong!2026")
        SiteMembership.objects.create(site=self.site, user=operator, role=SiteMembership.Role.OPERATOR)
        self.client.force_login(operator)
        response = self.client.get(reverse("monitoring:reading_add", kwargs={"asset_pk": self.asset.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Meter / asset")
