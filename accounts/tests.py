from django.test import TestCase
from django.urls import reverse
from django.contrib.auth.models import Group
from .forms import RegistrationForm
from .models import User, Profile


class AccountWorkflowTests(TestCase):
    def test_registration_creates_custom_user_and_profile(self):
        form = RegistrationForm(data={
            "username": "energyuser", "email": "energy@example.com", "first_name": "Energy",
            "last_name": "User", "phone": "+359 888 123 456", "organization": "Grid Labs",
            "password1": "GridStrong!2026", "password2": "GridStrong!2026",
        })
        self.assertTrue(form.is_valid(), form.errors)
        user = form.save()
        self.assertEqual(user.role, User.Role.MEMBER)
        self.assertTrue(user.check_password("GridStrong!2026"))
        self.assertTrue(Profile.objects.filter(user=user).exists())

    def test_registration_rejects_mismatched_passwords(self):
        form = RegistrationForm(data={
            "username": "energyuser", "email": "energy@example.com", "password1": "GridStrong!2026",
            "password2": "DifferentStrong!2026",
        })
        self.assertFalse(form.is_valid())
        self.assertIn("password2", form.errors)

    def test_registration_rejects_duplicate_email_case_insensitively(self):
        User.objects.create_user(username="first", email="energy@example.com", password="GridStrong!2026")
        form = RegistrationForm(data={
            "username": "second", "email": "ENERGY@example.com", "password1": "GridStrong!2026",
            "password2": "GridStrong!2026",
        })
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors)

    def test_public_home_is_accessible_anonymously(self):
        response = self.client.get(reverse("core:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Make every")

    def test_dashboard_requires_authentication(self):
        response = self.client.get(reverse("core:dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("accounts:login"), response.url)

    def test_authenticated_user_can_open_own_profile(self):
        user = User.objects.create_user(username="voltuser", email="volt@example.com", password="GridStrong!2026")
        self.client.force_login(user)
        response = self.client.get(reverse("accounts:profile"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "voltuser")

    def test_user_can_login_and_logout(self):
        User.objects.create_user(username="login-user", email="login@example.com", password="GridStrong!2026")
        login_response = self.client.post(reverse("accounts:login"), {
            "username": "login-user", "password": "GridStrong!2026",
        })
        self.assertEqual(login_response.status_code, 302)
        self.assertTrue(self.client.session.get("_auth_user_id"))
        logout_response = self.client.post(reverse("accounts:logout"))
        self.assertEqual(logout_response.status_code, 302)
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_default_groups_have_distinct_permissions(self):
        operators = Group.objects.get(name="Energy Operators")
        analysts = Group.objects.get(name="Energy Analysts")
        self.assertTrue(operators.permissions.filter(codename="change_energysite").exists())
        self.assertFalse(analysts.permissions.filter(codename="change_energysite").exists())
        self.assertTrue(analysts.permissions.filter(codename="view_meterreading").exists())
        self.assertFalse(analysts.permissions.filter(codename="add_meterreading").exists())
