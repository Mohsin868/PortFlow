
from django import forms

from freight.models import Container
from .models import YardSlot


class ContainerAssignmentForm(forms.Form):
    container = forms.ModelChoiceField(
        queryset=Container.objects.none(),
        label="Container",
        empty_label="Select a container",
    )

    slot = forms.ModelChoiceField(
        queryset=YardSlot.objects.none(),
        label="Yard Slot",
        empty_label="Select a yard slot",
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["container"].queryset = (
            Container.objects.filter(
                status=Container.Status.ARRIVED,
                manifest__status="processing",
                yard_slot__isnull=True,
            )
            .select_related("manifest")
            .order_by("container_number")
        )

        self.fields["slot"].queryset = (
            YardSlot.objects.filter(
                is_active=True,
                zone__is_active=True,
                zone__yard__is_active=True,
                status__in=[
                    YardSlot.Status.AVAILABLE,
                    YardSlot.Status.OCCUPIED,
                ],
            )
            .select_related("zone", "zone__yard")
            .order_by("zone__yard__name", "zone__name", "code")
        )

    def clean(self):
        cleaned_data = super().clean()
        slot = cleaned_data.get("slot")

        if slot and slot.containers.count() >= slot.capacity:
            self.add_error(
                "slot",
                "This slot has reached its capacity.",
            )

        return cleaned_data
