from django import forms
from django.utils import timezone
from .models import BorrowRequest


class BorrowRequestForm(forms.ModelForm):

    class Meta:
        model = BorrowRequest
        fields = ("message", "due_date")

        widgets = {
            "message": forms.Textarea(
                attrs={
                    "rows": 4,
                    "placeholder": "Why do you need this item?"
                }
            ),
            "due_date": forms.DateInput(
                attrs={"type": "date"}
            ),
        }

    def clean_due_date(self):
        due_date = self.cleaned_data["due_date"]

        if due_date <= timezone.localdate():
            raise forms.ValidationError(
                "Return date must be in the future."
            )

        return due_date