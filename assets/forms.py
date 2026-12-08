from django import forms
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError
from .models import EnergySite, EnergyAsset, AssetTag, SiteMembership

User = get_user_model()


class SiteForm(forms.ModelForm):
    owner_preview = forms.CharField(label="Site owner", disabled=True, required=False)

    class Meta:
        model = EnergySite
        fields = ("owner_preview", "name", "description", "address", "city", "country", "timezone", "capacity_kw", "is_active")
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "e.g. Sofia Central Substation"}),
            "description": forms.Textarea(attrs={"rows": 3, "placeholder": "Purpose, operating notes, or site context"}),
            "address": forms.TextInput(attrs={"placeholder": "Street address"}),
            "city": forms.TextInput(attrs={"placeholder": "City"}),
            "country": forms.TextInput(attrs={"placeholder": "Country"}),
            "timezone": forms.TextInput(attrs={"placeholder": "Europe/Sofia"}),
            "capacity_kw": forms.NumberInput(attrs={"min": "0.01", "step": "0.01", "placeholder": "Installed capacity in kW"}),
        }
        labels = {"capacity_kw": "Installed capacity (kW)", "is_active": "Site is operational"}
        help_texts = {"capacity_kw": "Enter the combined rated site capacity."}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        owner = getattr(self.instance, "owner", None)
        self.fields["owner_preview"].initial = str(owner) if owner and owner.pk else "Assigned to your account on creation"

    def clean_capacity_kw(self):
        value = self.cleaned_data["capacity_kw"]
        if value <= 0:
            raise ValidationError("Capacity must be greater than zero.")
        return value

    def clean_timezone(self):
        value = self.cleaned_data["timezone"].strip()
        try:
            ZoneInfo(value)
        except (ZoneInfoNotFoundError, ValueError):
            raise ValidationError("Enter a valid IANA timezone, e.g. Europe/Sofia.")
        return value


class AssetForm(forms.ModelForm):
    site_label = forms.CharField(label="Site", disabled=True, required=False)

    class Meta:
        model = EnergyAsset
        fields = ("site_label", "name", "asset_type", "serial_number", "manufacturer", "installed_on", "rated_power_kw", "status", "assigned_to", "tags")
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Asset name"}),
            "serial_number": forms.TextInput(attrs={"placeholder": "Unique manufacturer serial number"}),
            "manufacturer": forms.TextInput(attrs={"placeholder": "Manufacturer (optional)"}),
            "installed_on": forms.DateInput(attrs={"type": "date"}),
            "rated_power_kw": forms.NumberInput(attrs={"min": "0.01", "step": "0.01"}),
        }
        labels = {"rated_power_kw": "Rated power (kW)", "installed_on": "Installation date"}
        help_texts = {"tags": "Select all classifications that apply."}

    def __init__(self, *args, site=None, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.site = site or getattr(self.instance, "site", None)
        self.fields["site_label"].initial = str(self.site) if self.site else "Assigned from the site page"
        if self.site:
            allowed_ids = set(self.site.members.values_list("pk", flat=True)) | {self.site.owner_id}
            self.fields["assigned_to"].queryset = User.objects.filter(pk__in=allowed_ids, is_active=True).order_by("username")
        else:
            self.fields["assigned_to"].queryset = User.objects.none()
        if self.instance and self.instance.pk:
            self.fields["serial_number"].disabled = True
            self.fields["serial_number"].help_text = "Serial numbers are locked after asset registration."

    def clean_rated_power_kw(self):
        value = self.cleaned_data["rated_power_kw"]
        if value <= 0:
            raise ValidationError("Rated power must be greater than zero.")
        return value


class AssetTagForm(forms.ModelForm):
    class Meta:
        model = AssetTag
        fields = ("name", "color")
        widgets = {"name": forms.TextInput(attrs={"placeholder": "e.g. High voltage"}), "color": forms.TextInput(attrs={"type": "color"})}
        help_texts = {"color": "Choose a consistent color for this asset classification."}

    def clean_name(self):
        return self.cleaned_data["name"].strip()


class SiteMembershipForm(forms.ModelForm):
    class Meta:
        model = SiteMembership
        fields = ("user", "role")
        labels = {"user": "Team member", "role": "Access level"}
        help_texts = {"role": "Managers can coordinate site work; viewers have read-only access."}

    def __init__(self, *args, site=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.site = site
        self.fields["user"].queryset = User.objects.filter(is_active=True).order_by("username")

    def clean_user(self):
        user = self.cleaned_data["user"]
        if self.site and (user == self.site.owner or self.site.members.filter(pk=user.pk).exists()):
            raise ValidationError("This person already has access to the site.")
        return user
