from django.core.exceptions import ValidationError
from django.test import TestCase
from django.utils import timezone
from assets.models import EnergySite, EnergyAsset
from accounts.models import User
from .models import MaintenanceTicket
from .forms import MaintenanceTicketForm


class MaintenanceTicketTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="maintainer", email="maintainer@example.com", password="GridStrong!2026")
        self.site = EnergySite.objects.create(owner=self.user, name="Maintenance Site", address="3 Power Way", city="Sofia", capacity_kw=75)
        self.asset = EnergyAsset.objects.create(site=self.site, name="Backup Generator", serial_number="GEN-101", installed_on=timezone.localdate(), rated_power_kw=50)

    def test_resolved_ticket_requires_resolution_notes_at_model_level(self):
        ticket = MaintenanceTicket(
            asset=self.asset, title="Repair generator", description="Starter issue", status=MaintenanceTicket.Status.RESOLVED,
            opened_by=self.user,
        )
        with self.assertRaises(ValidationError):
            ticket.full_clean()

    def test_ticket_form_requires_resolution_notes(self):
        form = MaintenanceTicketForm(data={
            "title": "Repair generator", "description": "Starter issue", "priority": "high",
            "status": "resolved", "resolution_notes": "", "due_date": "",
        }, asset=self.asset, user=self.user)
        self.assertFalse(form.is_valid())
        self.assertIn("resolution_notes", form.errors)

    def test_ticket_model_supports_watchers_many_to_many(self):
        watcher = User.objects.create_user(username="watcher", email="watcher@example.com", password="GridStrong!2026")
        ticket = MaintenanceTicket.objects.create(asset=self.asset, title="Inspect", description="Inspect bearing", opened_by=self.user)
        ticket.watchers.add(watcher)
        self.assertEqual(ticket.watchers.get(), watcher)
