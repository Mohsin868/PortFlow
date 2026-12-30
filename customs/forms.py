
from django import forms

from freight.models import Container

from .models import (
    CustomsDeclaration,
    CustomsDuty,
    CustomsInspection,
)


class CustomsDeclarationForm(forms.ModelForm):

    class Meta:
        model = CustomsDeclaration

        fields = [
            "container",
            "declaration_number",
            "goods_description",
            "declared_value",
            "currency",
            "country_of_origin",
            "customs_office",
            "notes",
        ]

        widgets = {
            "goods_description": forms.Textarea(
                attrs={"rows": 4}
            ),
            "notes": forms.Textarea(
                attrs={"rows": 3}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["container"].queryset = (
            Container.objects.exclude(
                status=Container.Status.CANCELLED
            )
            .select_related("manifest")
            .order_by("container_number")
        )

        self.fields["container"].label_from_instance = (
            lambda container: (
                f"{container.container_number} "
                f"({container.get_status_display()})"
            )
        )


class CustomsInspectionForm(forms.ModelForm):

    class Meta:
        model = CustomsInspection

        fields = [
            "inspection_type",
            "outcome",
            "findings",
        ]

        widgets = {
            "findings": forms.Textarea(
                attrs={"rows": 4}
            ),
        }


class CustomsDutyForm(forms.ModelForm):

    class Meta:
        model = CustomsDuty

        fields = [
            "duty_type",
            "taxable_amount",
            "rate_percent",
            "notes",
        ]

        widgets = {
            "taxable_amount": forms.NumberInput(
                attrs={
                    "step": "0.01",
                    "min": "0",
                }
            ),
            "rate_percent": forms.NumberInput(
                attrs={
                    "step": "0.001",
                    "min": "0",
                    "max": "100",
                }
            ),
            "notes": forms.Textarea(
                attrs={"rows": 3}
            ),
        }

    def clean_rate_percent(self):
        rate = self.cleaned_data["rate_percent"]

        if rate > 100:
            raise forms.ValidationError(
                "Duty rate cannot exceed 100%."
            )

        return rate
