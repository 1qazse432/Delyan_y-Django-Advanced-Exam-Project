from django import forms
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from pathlib import Path
from PIL import Image, UnidentifiedImageError
from .models import MaintenanceTicket
from assets.models import EnergyAsset

User = get_user_model()


class MaintenanceTicketForm(forms.ModelForm):
    opened_by_label = forms.CharField(label="Opened by", disabled=True, required=False)

    class Meta:
        model = MaintenanceTicket
        fields = ("opened_by_label", "title", "description", "priority", "status", "assigned_to", "watchers", "due_date", "attachment", "resolution_notes")
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "Describe the maintenance issue"}),
            "description": forms.Textarea(attrs={"rows": 5, "placeholder": "Symptoms, observations, and troubleshooting performed"}),
            "due_date": forms.DateInput(attrs={"type": "date"}),
            "resolution_notes": forms.Textarea(attrs={"rows": 3, "placeholder": "Required when resolving a ticket"}),
        }
        labels = {"assigned_to": "Assigned technician", "watchers": "Notify / watch list", "attachment": "Supporting file"}
        help_texts = {"attachment": "Optional image or PDF, maximum 5 MB."}

    def __init__(self, *args, asset=None, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.asset = asset or getattr(self.instance, "asset", None)
        allowed_ids = set()
        if self.asset:
            allowed_ids = set(self.asset.site.members.values_list("pk", flat=True)) | {self.asset.site.owner_id}
        self.fields["assigned_to"].queryset = User.objects.filter(pk__in=allowed_ids, is_active=True).order_by("username")
        self.fields["watchers"].queryset = User.objects.filter(pk__in=allowed_ids, is_active=True).order_by("username")
        self.fields["opened_by_label"].initial = user.get_username() if user else ""

    def clean_attachment(self):
        attachment = self.cleaned_data.get("attachment")
        if not attachment:
            return attachment
        if attachment.size > 5 * 1024 * 1024:
            raise ValidationError("Files must be 5 MB or smaller.")

        extension = Path(attachment.name).suffix.lower()
        if extension == ".pdf":
            signature = attachment.read(5)
            attachment.seek(0)
            if signature != b"%PDF-":
                raise ValidationError("The uploaded file is not a valid PDF document.")
            return attachment

        if extension not in {".jpg", ".jpeg", ".png", ".webp"}:
            raise ValidationError("Upload a PDF or image file (JPEG, PNG, or WebP).")
        try:
            image = Image.open(attachment)
            image.verify()
            if image.format not in {"JPEG", "PNG", "WEBP"}:
                raise ValidationError("Upload a JPEG, PNG, or WebP image.")
        except (UnidentifiedImageError, OSError, ValueError):
            raise ValidationError("The uploaded image file is invalid or corrupted.")
        finally:
            attachment.seek(0)
        return attachment

    def clean(self):
        cleaned = super().clean()
        if cleaned.get("status") == MaintenanceTicket.Status.RESOLVED and not (cleaned.get("resolution_notes") or "").strip():
            self.add_error("resolution_notes", "Add resolution notes before marking a ticket as resolved.")
        return cleaned
