from datetime import date
from django.test import TestCase
from django.contrib.auth.models import Group
from django.urls import reverse
from .forms import SiteForm, AssetForm
from .models import EnergySite, EnergyAsset, SiteMembership
from accounts.models import User


class AssetAccessAndCrudTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username="owner", email="owner@example.com", password="GridStrong!2026")
        self.member = User.objects.create_user(username="member", email="member@example.com", password="GridStrong!2026")
        self.outsider = User.objects.create_user(username="outsider", email="outsider@example.com", password="GridStrong!2026")
        self.site = EnergySite.objects.create(owner=self.owner, name="Sofia Grid", address="1 Grid Road", city="Sofia", capacity_kw=1250)

    def test_site_detail_is_available_to_owner(self):
        self.client.force_login(self.owner)
        response = self.client.get(reverse("assets:site_detail", kwargs={"slug": self.site.slug}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Sofia Grid")

    def test_site_detail_is_hidden_from_unrelated_user(self):
        self.client.force_login(self.outsider)
        response = self.client.get(reverse("assets:site_detail", kwargs={"slug": self.site.slug}))
        self.assertEqual(response.status_code, 404)

    def test_site_member_can_access_site(self):
        SiteMembership.objects.create(site=self.site, user=self.member, role=SiteMembership.Role.VIEWER)
        self.client.force_login(self.member)
        response = self.client.get(reverse("assets:site_detail", kwargs={"slug": self.site.slug}))
        self.assertEqual(response.status_code, 200)

    def test_site_create_assigns_authenticated_owner(self):
        self.client.force_login(self.owner)
        response = self.client.post(reverse("assets:site_add"), {
            "name": "North Substation", "address": "2 Electric Avenue", "city": "Plovdiv",
            "country": "Bulgaria", "timezone": "Europe/Sofia", "capacity_kw": "500.00", "is_active": "on",
        })
        self.assertEqual(response.status_code, 302)
        created = EnergySite.objects.get(name="North Substation")
        self.assertEqual(created.owner, self.owner)

    def test_site_form_rejects_non_positive_capacity(self):
        form = SiteForm(data={
            "name": "Invalid Site", "address": "Somewhere", "city": "Sofia", "country": "Bulgaria",
            "timezone": "Europe/Sofia", "capacity_kw": "0", "is_active": "on",
        })
        self.assertFalse(form.is_valid())
        self.assertIn("capacity_kw", form.errors)

    def test_asset_update_locks_serial_number_field(self):
        asset = EnergyAsset.objects.create(site=self.site, name="Main Meter", serial_number="MTR-001", installed_on=date.today(), rated_power_kw=15)
        form = AssetForm(instance=asset, site=self.site, user=self.owner)
        self.assertTrue(form.fields["serial_number"].disabled)
        self.assertTrue(form.fields["site_label"].disabled)

    def test_asset_is_not_visible_outside_site_access(self):
        asset = EnergyAsset.objects.create(site=self.site, name="Main Meter", serial_number="MTR-002", installed_on=date.today(), rated_power_kw=15)
        self.client.force_login(self.outsider)
        response = self.client.get(reverse("assets:asset_detail", kwargs={"pk": asset.pk}))
        self.assertEqual(response.status_code, 404)

    def test_analyst_group_is_read_only_even_for_site_owner(self):
        analyst_group, _ = Group.objects.get_or_create(name="Energy Analysts")
        self.owner.groups.add(analyst_group)
        self.client.force_login(self.owner)
        response = self.client.get(reverse("assets:site_edit", kwargs={"slug": self.site.slug}))
        self.assertEqual(response.status_code, 403)

    def test_viewer_cannot_submit_meter_readings(self):
        SiteMembership.objects.create(site=self.site, user=self.member, role=SiteMembership.Role.VIEWER)
        asset = EnergyAsset.objects.create(site=self.site, name="Viewer Meter", serial_number="MTR-VIEW", installed_on=date.today(), rated_power_kw=5)
        self.client.force_login(self.member)
        response = self.client.get(reverse("monitoring:reading_add", kwargs={"asset_pk": asset.pk}))
        self.assertEqual(response.status_code, 403)
