from django import forms
from django.contrib.auth import get_user_model, password_validation
from django.core.exceptions import ValidationError
from .models import Profile

User = get_user_model()


class RegistrationForm(forms.ModelForm):
    password1 = forms.CharField(label="Password", widget=forms.PasswordInput(attrs={"placeholder": "At least 10 characters"}))
    password2 = forms.CharField(label="Confirm password", widget=forms.PasswordInput(attrs={"placeholder": "Repeat your password"}))

    class Meta:
        model = User
        fields = ("username", "email", "first_name", "last_name", "phone", "organization")
        widgets = {
            "username": forms.TextInput(attrs={"placeholder": "Choose a username", "autocomplete": "username"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com", "autocomplete": "email"}),
            "first_name": forms.TextInput(attrs={"placeholder": "First name"}),
            "last_name": forms.TextInput(attrs={"placeholder": "Last name"}),
            "phone": forms.TextInput(attrs={"placeholder": "+359 88 000 0000"}),
            "organization": forms.TextInput(attrs={"placeholder": "Company or organization (optional)"}),
        }
        labels = {"organization": "Organization"}
        help_texts = {"username": "Use 150 characters or fewer. Letters, digits and @/./+/-/_ only."}
        error_messages = {"email": {"unique": "An account with this email already exists."}}

    def clean_email(self):
        email = self.cleaned_data["email"].lower().strip()
        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("An account with this email already exists.")
        return email

    def clean(self):
        cleaned = super().clean()
        password1, password2 = cleaned.get("password1"), cleaned.get("password2")
        if password1 and password2 and password1 != password2:
            self.add_error("password2", "The two passwords do not match.")
        if password1:
            candidate = User(username=cleaned.get("username", ""), email=cleaned.get("email", ""))
            try:
                password_validation.validate_password(password1, candidate)
            except ValidationError as error:
                self.add_error("password1", error)
        return cleaned

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"].lower().strip()
        user.set_password(self.cleaned_data["password1"])
        if commit:
            user.save()
        return user


class ProfileUpdateForm(forms.ModelForm):
    account_name = forms.CharField(label="Account", disabled=True, required=False, help_text="Contact an administrator to change your username.")

    class Meta:
        model = Profile
        fields = ("account_name", "job_title", "bio", "avatar", "notification_opt_in")
        widgets = {
            "job_title": forms.TextInput(attrs={"placeholder": "e.g. Facilities Engineer"}),
            "bio": forms.Textarea(attrs={"rows": 4, "placeholder": "A short professional introduction"}),
        }
        labels = {"notification_opt_in": "Receive operational notifications"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user_id:
            self.fields["account_name"].initial = self.instance.user.get_username()
