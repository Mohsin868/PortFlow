
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, Q

from freight.models import Container, FreightManifest

from .models import YardSlot


def get_yard_capacity(yard):
    slot_counts = YardSlot.objects.filter(
        zone__yard=yard
    ).aggregate(
        total=Count("id"),
        available=Count(
            "id",
            filter=Q(status=YardSlot.Status.AVAILABLE),
        ),
        occupied=Count(
            "id",
            filter=Q(status=YardSlot.Status.OCCUPIED),
        ),
        blocked=Count(
            "id",
            filter=Q(status=YardSlot.Status.BLOCKED),
        ),
        maintenance=Count(
            "id",
            filter=Q(status=YardSlot.Status.MAINTENANCE),
        ),
    )

    total = slot_counts["total"]
    occupied = slot_counts["occupied"]

    utilization = round((occupied / total) * 100, 2) if total else 0

    return {
        "yard": yard,
        "total_slots": total,
        "available_slots": slot_counts["available"],
        "occupied_slots": occupied,
        "blocked_slots": slot_counts["blocked"],
        "maintenance_slots": slot_counts["maintenance"],
        "utilization_percentage": utilization,
    }


@transaction.atomic
def assign_container_to_slot(container_id, slot_id):
    container = (
        Container.objects.select_for_update()
        .select_related("manifest")
        .get(pk=container_id)
    )

    slot = (
        YardSlot.objects.select_for_update()
        .select_related("zone__yard")
        .get(pk=slot_id)
    )

    if container.manifest.status != FreightManifest.Status.PROCESSING:
        raise ValidationError(
            "Only containers belonging to processing manifests can be assigned."
        )

    if container.status != Container.Status.ARRIVED:
        raise ValidationError(
            "Only arrived containers can be assigned to the yard."
        )

    if container.yard_slot_id is not None:
        raise ValidationError(
            "This container is already assigned to a yard slot."
        )

    if not slot.is_active or not slot.zone.is_active or not slot.zone.yard.is_active:
        raise ValidationError(
            "The selected yard slot, zone, or yard is inactive."
        )

    if slot.status in (
        YardSlot.Status.BLOCKED,
        YardSlot.Status.MAINTENANCE,
    ):
        raise ValidationError(
            "The selected yard slot is blocked or under maintenance."
        )

    current_count = slot.containers.count()

    if current_count >= slot.capacity:
        raise ValidationError(
            "The selected yard slot has reached its capacity."
        )

    if slot.status == YardSlot.Status.AVAILABLE and current_count > 0:
        raise ValidationError(
            "The yard slot status is inconsistent with its assigned containers."
        )

    if slot.status == YardSlot.Status.OCCUPIED and current_count == 0:
        raise ValidationError(
            "The yard slot status is inconsistent with its assigned containers."
        )

    container.yard_slot = slot
    container.status = Container.Status.IN_YARD
    container.save(
        update_fields=["yard_slot", "status", "updated_at"]
    )

    slot.status = YardSlot.Status.OCCUPIED
    slot.save(update_fields=["status", "updated_at"])

    return container
