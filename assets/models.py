from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.utils.text import slugify
from core.models import TimeStampedModel


class EnergySite(TimeStampedModel):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="owned_sites")
    members = models.ManyToManyField(settings.AUTH_USER_MODEL, through="SiteMembership", related_name="energy_sites", blank=True)
    name = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True, blank=True)
    description = models.TextField(blank=True)
    address = models.CharField(max_length=220)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=80, default="Bulgaria")
    timezone = models.CharField(max_length=64, default="Europe/Sofia")
    capacity_kw = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0.01)])
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        permissions = [("manage_site_members", "Can manage site members")]

    def clean(self):
        super().clean()
        if self.capacity_kw is not None and self.capacity_kw <= 0:
            raise ValidationError({"capacity_kw": "Installed capacity must be greater than zero."})

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name) or "energy-site"
            candidate, suffix = base, 2
            while EnergySite.objects.exclude(pk=self.pk).filter(slug=candidate).exists():
                candidate = f"{base}-{suffix}"
                suffix += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class SiteMembership(TimeStampedModel):
    class Role(models.TextChoices):
        MANAGER = "manager", "Manager"
        OPERATOR = "operator", "Operator"
        VIEWER = "viewer", "Viewer"

    site = models.ForeignKey(EnergySite, on_delete=models.CASCADE, related_name="memberships")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="site_memberships")
    role = models.CharField(max_length=12, choices=Role.choices, default=Role.VIEWER)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["site", "user"], name="unique_site_member")]
        ordering = ["site__name", "user__username"]

    def __str__(self):
        return f"{self.user} — {self.site} ({self.get_role_display()})"


class AssetTag(TimeStampedModel):
    name = models.CharField(max_length=48, unique=True)
    slug = models.SlugField(max_length=56, unique=True, blank=True)
    color = models.CharField(max_length=7, default="#2563eb", validators=[RegexValidator(r"^#[0-9A-Fa-f]{6}$", "Enter a valid six-digit hex color such as #2563eb.")], help_text="Hex color, e.g. #2563eb")

    class Meta:
        ordering = ["name"]

    def clean(self):
        super().clean()
        if self.color and (len(self.color) != 7 or not self.color.startswith("#")):
            raise ValidationError({"color": "Enter a valid six-digit hex color such as #2563eb."})

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.name) or "asset-tag"
            candidate, suffix = base, 2
            while AssetTag.objects.exclude(pk=self.pk).filter(slug=candidate).exists():
                candidate = f"{base}-{suffix}"
                suffix += 1
            self.slug = candidate
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class EnergyAsset(TimeStampedModel):
    class AssetType(models.TextChoices):
        METER = "meter", "Smart meter"
        TRANSFORMER = "transformer", "Transformer"
        SOLAR = "solar", "Solar array"
        BATTERY = "battery", "Battery storage"
        GENERATOR = "generator", "Generator"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        ACTIVE = "active", "Active"
        MAINTENANCE = "maintenance", "Under maintenance"
        INACTIVE = "inactive", "Inactive"

    site = models.ForeignKey(EnergySite, on_delete=models.CASCADE, related_name="assets")
    name = models.CharField(max_length=120)
    asset_type = models.CharField(max_length=20, choices=AssetType.choices, default=AssetType.METER)
    serial_number = models.CharField(max_length=64, unique=True)
    manufacturer = models.CharField(max_length=100, blank=True)
    installed_on = models.DateField()
    rated_power_kw = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)])
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.ACTIVE)
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="assigned_assets")
    tags = models.ManyToManyField(AssetTag, related_name="assets", blank=True)

    class Meta:
        ordering = ["site__name", "name"]
        indexes = [models.Index(fields=["site", "status"], name="asset_site_status_idx"), models.Index(fields=["serial_number"], name="asset_serial_idx")]

    def clean(self):
        super().clean()
        from django.utils import timezone
        if self.installed_on and self.installed_on > timezone.localdate():
            raise ValidationError({"installed_on": "Installation date cannot be in the future."})

    def __str__(self):
        return f"{self.name} ({self.serial_number})"
