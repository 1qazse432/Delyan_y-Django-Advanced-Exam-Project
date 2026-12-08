from django import forms
from django.core.exceptions import ValidationError
from django.contrib.auth import get_user_model
from .models import EnergyInvoice, EnergyTariff

User = get_user_model()


class InvoiceForm(forms.ModelForm):
    creator_label = forms.CharField(label="Created by", disabled=True, required=False)

    class Meta:
        model = EnergyInvoice
        fields = ("creator_label", "site", "period_start", "period_end", "consumed_kwh", "unit_rate", "status", "due_date")
        widgets = {
            "period_start": forms.DateInput(attrs={"type": "date"}),
            "period_end": forms.DateInput(attrs={"type": "date"}),
            "consumed_kwh": forms.NumberInput(attrs={"min": "0", "step": "0.001"}),
            "unit_rate": forms.NumberInput(attrs={"min": "0.0001", "step": "0.0001"}),
            "due_date": forms.DateInput(attrs={"type": "date"}),
        }
        labels = {"unit_rate": "Unit rate (€/kWh)", "consumed_kwh": "Consumption (kWh)"}
        help_texts = {"unit_rate": "Total is calculated automatically from consumption × rate."}

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["site"].queryset = self.fields["site"].queryset.filter(owner=user).distinct() if user else self.fields["site"].queryset.none()
        self.fields["creator_label"].initial = user.get_username() if user else ""

    def clean(self):
        cleaned = super().clean()
        start, end = cleaned.get("period_start"), cleaned.get("period_end")
        if start and end and end < start:
            self.add_error("period_end", "Period end must be on or after period start.")
        return cleaned


class TariffForm(forms.ModelForm):
    creator_label = forms.CharField(label="Created by", disabled=True, required=False)

    class Meta:
        model = EnergyTariff
        fields = ("creator_label", "site", "name", "rate_per_kwh", "effective_from", "effective_until")
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g. Standard commercial"}),
            "rate_per_kwh": forms.NumberInput(attrs={"min": "0.0001", "step": "0.0001"}),
            "effective_from": forms.DateInput(attrs={"type": "date"}),
            "effective_until": forms.DateInput(attrs={"type": "date"}),
        }
        labels = {"rate_per_kwh": "Rate (€/kWh)", "effective_from": "Effective from", "effective_until": "Effective until"}

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["site"].queryset = self.fields["site"].queryset.filter(owner=user).distinct() if user else self.fields["site"].queryset.none()
        self.fields["creator_label"].initial = user.get_username() if user else ""

    def clean(self):
        cleaned = super().clean()
        start, end = cleaned.get("effective_from"), cleaned.get("effective_until")
        if start and end and end < start:
            self.add_error("effective_until", "End date must be on or after the effective date.")
        return cleaned
