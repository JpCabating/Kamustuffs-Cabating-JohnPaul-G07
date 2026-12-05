from django import forms
from .models import User
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import UserCreationForm
from django.core.exceptions import ValidationError

User = get_user_model()


class RegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=150)
    last_name = forms.CharField(max_length=150)
    email = forms.EmailField()

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email")

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email


class ProfileForm(forms.ModelForm):

    class Meta:
        model = User

        fields = (
            "username",
            "first_name",
            "last_name",
        )

    def clean_username(self):
        username = self.cleaned_data["username"]
        if username != self.instance.username and User.objects.filter(
            username__iexact=username
        ).exclude(pk=self.instance.pk).exists():
            raise ValidationError(
                User._meta.get_field("username").error_messages["unique"],
                code="unique",
            )
        return username

    def clean_first_name(self):

        value = self.cleaned_data["first_name"].strip()

        if not value:
            raise forms.ValidationError(
                "First name is required."
            )

        return value

    def clean_last_name(self):

        value = self.cleaned_data["last_name"].strip()

        if not value:
            raise forms.ValidationError(
                "Last name is required."
            )

        return value
