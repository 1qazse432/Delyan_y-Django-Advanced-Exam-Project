from django.db import migrations, models
import django.core.validators
import decimal
import django.db.models.deletion
from django.conf import settings


class Migration(migrations.Migration):
    initial = True
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("assets", "0001_initial"),
    ]
    operations = [
        migrations.CreateModel(
            name="EnergyTariff",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("name", models.CharField(max_length=100)),
                ("rate_per_kwh", models.DecimalField(decimal_places=4, max_digits=9, validators=[django.core.validators.MinValueValidator(decimal.Decimal('0.0001'))])),
                ("effective_from", models.DateField()),
                ("effective_until", models.DateField(blank=True, null=True)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="created_tariffs", to=settings.AUTH_USER_MODEL)),
                ("site", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="tariffs", to="assets.energysite")),
            ],
            options={"ordering": ["-effective_from", "name"]},
        ),
        migrations.AddConstraint(model_name="energytariff", constraint=models.UniqueConstraint(fields=("site", "name", "effective_from"), name="unique_site_tariff_date")),
        migrations.CreateModel(
            name="EnergyInvoice",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("period_start", models.DateField()),
                ("period_end", models.DateField()),
                ("consumed_kwh", models.DecimalField(decimal_places=3, max_digits=12, validators=[django.core.validators.MinValueValidator(0)])),
                ("unit_rate", models.DecimalField(decimal_places=4, max_digits=9, validators=[django.core.validators.MinValueValidator(decimal.Decimal('0.0001'))])),
                ("total_amount", models.DecimalField(decimal_places=2, default=decimal.Decimal('0.00'), max_digits=14)),
                ("status", models.CharField(choices=[("draft", "Draft"), ("issued", "Issued"), ("paid", "Paid"), ("overdue", "Overdue")], default="draft", max_length=12)),
                ("due_date", models.DateField(blank=True, null=True)),
                ("created_by", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="created_invoices", to=settings.AUTH_USER_MODEL)),
                ("site", models.ForeignKey(on_delete=django.db.models.deletion.PROTECT, related_name="invoices", to="assets.energysite")),
            ],
            options={"ordering": ["-period_end", "site__name"]},
        ),
        migrations.AddConstraint(model_name="energyinvoice", constraint=models.UniqueConstraint(fields=("site", "period_start", "period_end"), name="unique_site_invoice_period")),
    ]
