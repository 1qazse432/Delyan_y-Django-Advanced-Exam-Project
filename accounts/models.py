from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator
from django.db import models
from django.conf import settings


class User(AbstractUser):
    """Custom account model with operational role and contact details."""

    class Role(models.TextChoices):
        MEMBER = "member", "Member"
        OPERATOR = "operator", "Energy operator"
        ANALYST = "analyst", "Energy analyst"

    email = models.EmailField("email address", unique=True)
    phone = models.CharField(
        max_length=24,
        blank=True,
        validators=[RegexValidator(r"^[+0-9() .-]{6,24}$", "Enter a valid phone number.")],
    )
    role = models.CharField(max_length=16, choices=Role.choices, default=Role.MEMBER)
    organization = models.CharField(max_length=120, blank=True)

    def __str__(self):
        return self.get_full_name() or self.username

    @property
    def is_energy_operator(self):
        return self.is_staff or self.role == self.Role.OPERATOR or self.groups.filter(name="Energy Operators").exists()


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    job_title = models.CharField(max_length=80, blank=True)
    bio = models.TextField(max_length=500, blank=True)
    avatar = models.ImageField(upload_to="profiles/", blank=True, null=True)
    notification_opt_in = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Profile: {self.user}"
