
from django import forms

from freight.models import Container

from .models import SecurityInspection


class SecurityInspectionForm(forms.ModelForm):

    class Meta:
        model = SecurityInspection
        fields = (
            "container",
            "inspection_type",
            "outcome",
            "findings",
        )
        widgets = {
            "findings": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["container"].queryset = (
            Container.objects.filter(
                status=Container.Status.IN_YARD,
                manifest__status="processing",
            )
            .select_related("manifest")
            .order_by("container_number")
        )


class SecurityHoldForm(forms.Form):

    container = forms.ModelChoiceField(
        queryset=Container.objects.none(),
        empty_label="Select a container",
    )

    reason = forms.CharField(
        min_length=5,
        widget=forms.Textarea(attrs={"rows": 4}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["container"].queryset = (
            Container.objects.exclude(
                status__in=[
                    Container.Status.DEPARTED,
                    Container.Status.CANCELLED,
                ]
            )
            .select_related("manifest")
            .order_by("container_number")
        )


class SecurityHoldReleaseForm(forms.Form):

    resolution_notes = forms.CharField(
        min_length=1,
        widget=forms.Textarea(attrs={"rows": 4}),
    )
