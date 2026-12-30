
from django import forms

from .models import Container, FreightManifest, Wagon


class FreightManifestForm(forms.ModelForm):

    class Meta:
        model = FreightManifest

        fields = [
            "manifest_number",
            "transport_mode",
            "carrier_name",
            "origin",
            "destination",
            "expected_arrival",
            "notes",
        ]

        widgets = {
            "manifest_number": forms.TextInput(attrs={
                "placeholder": "e.g. PF-2027-0001",
            }),
            "carrier_name": forms.TextInput(attrs={
                "placeholder": "Enter carrier or logistics company",
            }),
            "origin": forms.TextInput(attrs={
                "placeholder": "e.g. Karachi",
            }),
            "destination": forms.TextInput(attrs={
                "placeholder": "e.g. Lahore",
            }),
            "expected_arrival": forms.DateTimeInput(
                attrs={"type": "datetime-local"},
                format="%Y-%m-%dT%H:%M",
            ),
            "notes": forms.Textarea(attrs={
                "rows": 4,
                "placeholder": "Additional freight information...",
            }),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["expected_arrival"].input_formats = [
            "%Y-%m-%dT%H:%M",
        ]


class WagonForm(forms.ModelForm):

    class Meta:
        model = Wagon

        fields = [
            "wagon_number",
            "wagon_type",
            "sequence_number",
            "payload_capacity_tons",
            "notes",
        ]


class ContainerForm(forms.ModelForm):

    class Meta:
        model = Container

        fields = [
            "container_number",
            "wagon",
            "seal_number",
            "size_type",
            "container_type",
            "cargo_description",
            "gross_weight_tons",
            "declared_value",
            "origin_country",
            "destination",
        ]

    def __init__(self, *args, **kwargs):
        manifest = kwargs.pop("manifest", None)
        super().__init__(*args, **kwargs)

        if manifest is not None:
            self.fields["wagon"].queryset = Wagon.objects.filter(
                manifest=manifest
            )
