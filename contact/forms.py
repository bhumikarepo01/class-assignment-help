from django import forms

from .models import ContactEnquiry


class ContactEnquiryForm(forms.ModelForm):

    class Meta:
        model = ContactEnquiry

        fields = [
            "full_name",
            "email",
            "subject",
            "message",
        ]

        labels = {
            "full_name": "Full name",
            "email": "Email address",
            "subject": "Subject",
            "message": "Describe your problem",
        }

        widgets = {
            "full_name": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "Enter your full name",
                "autocomplete": "name",
            }),

            "email": forms.EmailInput(attrs={
                "class": "form-control",
                "placeholder": "Enter your email address",
                "autocomplete": "email",
            }),

            "subject": forms.TextInput(attrs={
                "class": "form-control",
                "placeholder": "How can we help you?",
            }),

            "message": forms.Textarea(attrs={
                "class": "form-control",
                "placeholder": "Describe your problem or enquiry...",
                "rows": 5,
            }),
        }