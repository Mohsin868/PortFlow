
from django import forms

from customs.models import CustomsDeclaration
from freight.models import Container, FreightManifest

from .models import StorageLocation


class WarehouseReceiptForm(forms.Form):

    container = forms.ModelChoiceField(
        queryset=Container.objects.none(),
        empty_label="Select a container",
    )

    storage_location = forms.ModelChoiceField(
        queryset=StorageLocation.objects.none(),
        empty_label="Select a storage location",
    )

    notes = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"rows": 3}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["container"].queryset = (
            Container.objects
            .filter(
                status=Container.Status.IN_YARD,
                manifest__status=FreightManifest.Status.PROCESSING,
                customs_declaration__status=(
                    CustomsDeclaration.Status.APPROVED
                ),
            )
            .select_related("manifest")
            .order_by("container_number")
        )

        self.fields["storage_location"].queryset = (
            StorageLocation.objects
            .filter(
                is_active=True,
                zone__is_active=True,
                zone__warehouse__is_active=True,
            )
            .exclude(
                status__in=[
                    StorageLocation.Status.BLOCKED,
                    StorageLocation.Status.MAINTENANCE,
                ]
            )
            .select_related("zone__warehouse")
            .order_by("zone__warehouse__name", "zone__code", "location_code")
        )
