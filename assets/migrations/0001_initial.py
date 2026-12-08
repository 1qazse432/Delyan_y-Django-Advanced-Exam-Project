import django.core.validators
from django.db import migrations, models
import django.db.models.deletion
from django.conf import settings


class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(
            name="AssetTag",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("name", models.CharField(max_length=48, unique=True)),
                ("slug", models.SlugField(blank=True, max_length=56, unique=True)),
                ("color", models.CharField(default="#2563eb", help_text="Hex color, e.g. #2563eb", max_length=7, validators=[django.core.validators.RegexValidator(r"^#[0-9A-Fa-f]{6}$", "Enter a valid six-digit hex color such as #2563eb.")])),
            ],
            options={"ordering": ["name"]},
        ),
        migrations.CreateModel(
            name="EnergySite",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("name", models.CharField(max_length=120)),
                ("slug", models.SlugField(blank=True, max_length=140, unique=True)),
                ("description", models.TextField(blank=True)),
                ("address", models.CharField(max_length=220)),
                ("city", models.CharField(max_length=100)),
                ("country", models.CharField(default="Bulgaria", max_length=80)),
                ("timezone", models.CharField(default="Europe/Sofia", max_length=64)),
                ("capacity_kw", models.DecimalField(decimal_places=2, max_digits=12, validators=[django.core.validators.MinValueValidator(0.01)])),
                ("is_active", models.BooleanField(default=True)),
                ("owner", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="owned_sites", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["name"], "permissions": [("manage_site_members", "Can manage site members")]},
        ),
        migrations.CreateModel(
            name="SiteMembership",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("role", models.CharField(choices=[("manager", "Manager"), ("operator", "Operator"), ("viewer", "Viewer")], default="viewer", max_length=12)),
                ("site", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="memberships", to="assets.energysite")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="site_memberships", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["site__name", "user__username"]},
        ),
        migrations.AddField(
            model_name="energysite",
            name="members",
            field=models.ManyToManyField(blank=True, related_name="energy_sites", through="assets.SiteMembership", to=settings.AUTH_USER_MODEL),
        ),
        migrations.AddConstraint(
            model_name="sitemembership",
            constraint=models.UniqueConstraint(fields=("site", "user"), name="unique_site_member"),
        ),
        migrations.CreateModel(
            name="EnergyAsset",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("name", models.CharField(max_length=120)),
                ("asset_type", models.CharField(choices=[("meter", "Smart meter"), ("transformer", "Transformer"), ("solar", "Solar array"), ("battery", "Battery storage"), ("generator", "Generator"), ("other", "Other")], default="meter", max_length=20)),
                ("serial_number", models.CharField(max_length=64, unique=True)),
                ("manufacturer", models.CharField(blank=True, max_length=100)),
                ("installed_on", models.DateField()),
                ("rated_power_kw", models.DecimalField(decimal_places=2, max_digits=10, validators=[django.core.validators.MinValueValidator(0.01)])),
                ("status", models.CharField(choices=[("active", "Active"), ("maintenance", "Under maintenance"), ("inactive", "Inactive")], default="active", max_length=16)),
                ("assigned_to", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="assigned_assets", to=settings.AUTH_USER_MODEL)),
                ("site", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="assets", to="assets.energysite")),
                ("tags", models.ManyToManyField(blank=True, related_name="assets", to="assets.assettag")),
            ],
            options={"ordering": ["site__name", "name"]},
        ),
        migrations.AddIndex(model_name="energyasset", index=models.Index(fields=["site", "status"], name="asset_site_status_idx")),
        migrations.AddIndex(model_name="energyasset", index=models.Index(fields=["serial_number"], name="asset_serial_idx")),
    ]
