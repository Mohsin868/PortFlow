
from django import forms

from .models import GateRelease


class GateReleaseForm(forms.ModelForm):

    class Meta:
        model = GateRelease
        fields = (
            "vehicle_registration",
            "driver_name",
            "release_notes",
        )
        widgets = {
            "vehicle_registration": forms.TextInput(
                attrs={"placeholder": "e.g. LEB-1234"}
            ),
            "driver_name": forms.TextInput(
                attrs={"placeholder": "Driver full name"}
            ),
            "release_notes": forms.Textarea(
                attrs={
                    "rows": 3,
                    "placeholder": "Optional release notes",
                }
            ),
        }

    def clean_vehicle_registration(self):
        value = self.cleaned_data["vehicle_registration"].strip().upper()

        if len(value) < 3:
            raise forms.ValidationError(
                "Enter a valid vehicle registration."
            )

        return value

    def clean_driver_name(self):
        value = self.cleaned_data["driver_name"].strip()

        if len(value) < 2:
            raise forms.ValidationError(
                "Enter a valid driver name."
            )

        return value
