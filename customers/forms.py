from django import forms
from django.contrib.auth.forms import (
    AuthenticationForm,
    BaseUserCreationForm,
    UserChangeForm,
)

from .models import User


class CustomUserCreationForm(BaseUserCreationForm):
    """Admin-only creation form: retains Django password validation."""

    class Meta:
        model = User
        fields = ("email", "first_name", "last_name", "phone_number")

    def clean_email(self):
        return User.objects.normalize_email(self.cleaned_data["email"])


class CustomUserChangeForm(UserChangeForm):
    class Meta:
        model = User
        fields = "__all__"

    def clean_email(self):
        return User.objects.normalize_email(self.cleaned_data["email"])


class EmailAuthenticationForm(AuthenticationForm):
    """Style Django's built-in, validated session login form."""

    username = forms.EmailField(
        label="Email",
        max_length=254,
        widget=forms.EmailInput(
            attrs={"class": "form-control", "autocomplete": "email", "autofocus": True}
        ),
    )
    password = forms.CharField(
        label="Password",
        strip=False,
        widget=forms.PasswordInput(
            attrs={"class": "form-control", "autocomplete": "current-password"}
        ),
    )

class CustomerRegistrationForm(BaseUserCreationForm):
    """Public customer registration form."""

    class Meta:
        model = User
        fields = (
            "first_name",
            "last_name",
            "email",
            "phone_number",
        )

        labels = {
            "phone_number": "Contact number",
        }

        widgets = {
            "first_name": forms.TextInput(
                attrs={"autocomplete": "given-name"}
            ),
            "last_name": forms.TextInput(
                attrs={"autocomplete": "family-name"}
            ),
            "email": forms.EmailInput(
                attrs={"autocomplete": "email"}
            ),
            "phone_number": forms.TextInput(
                attrs={
                    "autocomplete": "tel",
                    "inputmode": "tel",
                    "placeholder": "+919876543210",
                }
            ),
        }

        help_texts = {
            "phone_number": "Include your country code.",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["first_name"].required = True
        self.fields["phone_number"].required = True

        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"

        for name in ("password1", "password2"):
            self.fields[name].widget.attrs[
                "autocomplete"
            ] = "new-password"

    def clean_email(self):
        email = User.objects.normalize_email(
            self.cleaned_data["email"]
        )

        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "An account already exists with this email. "
                "Please sign in."
            )

        return email

    def save(self, commit=True):
        user = super().save(commit=False)

        user.is_staff = False
        user.is_superuser = False
        user.is_active = True

        if commit:
            user.save()

        return user