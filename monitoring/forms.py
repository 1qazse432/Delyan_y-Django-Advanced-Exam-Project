from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import MeterReading, EnergyAlert


class MeterReadingForm(forms.ModelForm):
    asset_label = forms.CharField(label="Meter / asset", disabled=True, required=False)
    submitted_by_label = forms.CharField(label="Submitted by", disabled=True, required=False)

    class Meta:
        model = MeterReading
        fields = ("asset_label", "submitted_by_label", "recorded_at", "energy_kwh", "voltage_v", "current_a", "power_factor", "notes")
        widgets = {
            "recorded_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "energy_kwh": forms.NumberInput(attrs={"min": "0", "step": "0.001", "placeholder": "Energy consumed in kWh"}),
            "voltage_v": forms.NumberInput(attrs={"min": "0", "max": "1000", "step": "0.01"}),
            "current_a": forms.NumberInput(attrs={"min": "0", "step": "0.01"}),
            "power_factor": forms.NumberInput(attrs={"min": "0", "max": "1", "step": "0.001"}),
            "notes": forms.TextInput(attrs={"placeholder": "Optional reading context"}),
        }
        labels = {"energy_kwh": "Energy (kWh)", "voltage_v": "Voltage (V)", "current_a": "Current (A)", "power_factor": "Power factor"}
        help_texts = {"power_factor": "Valid range: 0.000–1.000. Values below 0.85 trigger a quality alert."}

    def __init__(self, *args, asset=None, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.asset = asset or getattr(self.instance, "asset", None)
        self.fields["asset_label"].initial = str(self.asset) if self.asset else "Assigned from the asset page"
        self.fields["submitted_by_label"].initial = getattr(user, "get_username", lambda: "")()

    def clean_power_factor(self):
        value = self.cleaned_data["power_factor"]
        if not 0 <= value <= 1:
            raise ValidationError("Power factor must be between 0 and 1.")
        return value

    def clean_recorded_at(self):
        value = self.cleaned_data["recorded_at"]
        if value and value > timezone.now():
            raise ValidationError("A meter reading cannot be recorded in the future.")
        return value


class AlertFilterForm(forms.Form):
    severity = forms.ChoiceField(choices=[("", "All severities")] + list(EnergyAlert.Severity.choices), required=False, label="Severity")
    acknowledged = forms.ChoiceField(choices=[("", "All alerts"), ("false", "Needs attention"), ("true", "Acknowledged")], required=False, label="Acknowledgement")
