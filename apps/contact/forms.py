"""Contact form with server-side validation and honeypot spam protection."""
from django import forms

from apps.contact.models import ContactMessage


class ContactForm(forms.ModelForm):
    # Hidden honeypot field — humans never fill this; bots often do.
    website = forms.CharField(required=False, widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))

    class Meta:
        model = ContactMessage
        fields = ["full_name", "email", "subject", "message"]
        widgets = {
            "full_name": forms.TextInput(
                attrs={
                    "placeholder": "Your full name",
                    "autocomplete": "name",
                    "class": "form-control",
                    "maxlength": "120",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "placeholder": "you@example.com",
                    "autocomplete": "email",
                    "class": "form-control",
                }
            ),
            "subject": forms.TextInput(
                attrs={
                    "placeholder": "What is this regarding?",
                    "class": "form-control",
                    "maxlength": "200",
                }
            ),
            "message": forms.Textarea(
                attrs={
                    "placeholder": "Share your message, collaboration idea, or inquiry...",
                    "rows": 5,
                    "class": "form-control",
                    "maxlength": "5000",
                }
            ),
        }

    def clean_full_name(self):
        value = (self.cleaned_data.get("full_name") or "").strip()
        if len(value) < 2:
            raise forms.ValidationError("Please enter your full name.")
        return value

    def clean_subject(self):
        value = (self.cleaned_data.get("subject") or "").strip()
        if len(value) < 3:
            raise forms.ValidationError("Please provide a short subject (at least 3 characters).")
        return value

    def clean_message(self):
        value = (self.cleaned_data.get("message") or "").strip()
        if len(value) < 10:
            raise forms.ValidationError("Please write a brief message (at least 10 characters).")
        return value
