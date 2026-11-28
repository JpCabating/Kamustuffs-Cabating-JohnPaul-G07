from django import forms
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError

User = get_user_model()


class RegistrationForm(forms.ModelForm):
    password1 = forms.CharField(label="Password", widget=forms.PasswordInput)
    password2 = forms.CharField(label="Confirm password", widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ("first_name", "last_name", "school_email")

    def clean_school_email(self):
        email = self.cleaned_data["school_email"].strip().lower()
        domain = settings.SCHOOL_EMAIL_DOMAIN
        # BR-01: school domain only
        if not email.endswith("@" + domain):
            raise ValidationError(f"Please use your school email (@{domain}).")
        # BR-02: one account per email
        if User.objects.filter(school_email__iexact=email).exists():
            raise ValidationError("An account with this email already exists.")
        return email

    def clean_password2(self):
        p1 = self.cleaned_data.get("password1")
        p2 = self.cleaned_data.get("password2")
        if p1 and p2 and p1 != p2:
            raise ValidationError("The two passwords do not match.")
        return p2

    def _post_clean(self):
        super()._post_clean()
        password = self.cleaned_data.get("password2")
        if password:
            try:
                # BR-04: minimum length 8 (plus Django's other validators)
                validate_password(password, self.instance)
            except ValidationError as error:
                self.add_error("password2", error)

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])  # stored hashed only
        user.role = User.Role.STUDENT  # BR-03: self-registration is always Student
        if commit:
            user.save()
        return user