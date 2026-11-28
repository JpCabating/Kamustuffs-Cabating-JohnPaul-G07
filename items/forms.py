from django import forms
from .models import Item


class ItemForm(forms.ModelForm):
    class Meta:
        model = Item
        fields = (
            "name",
            "category",
            "description",
            "photo",
        )

        widgets = {
            "description": forms.Textarea(
                attrs={"rows": 4}
            ),
        }

    def clean_name(self):
        name = self.cleaned_data["name"].strip()

        if not name:
            raise forms.ValidationError(
                "Item name is required."
            )

        return name

    def clean_description(self):
        description = self.cleaned_data["description"].strip()

        if not description:
            raise forms.ValidationError(
                "Description is required."
            )

        return description

    def clean_photo(self):
        photo = self.cleaned_data.get("photo")

        if photo and photo.size > 5 * 1024 * 1024:
            raise forms.ValidationError(
                "Image must not exceed 5 MB."
            )

        return photo