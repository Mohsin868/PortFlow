
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import Container, FreightManifest, Wagon

@transaction.atomic
def submit_manifest(manifest_id):
    """
    Submit a draft freight manifest.

    A manifest must contain at least one container
    before it can be submitted.
    """

    manifest = FreightManifest.objects.select_for_update().get(
        pk=manifest_id
    )

    if manifest.status != FreightManifest.Status.DRAFT:
        raise ValidationError(
            "Only draft manifests can be submitted."
        )

    if not manifest.containers.exists():
        raise ValidationError(
            "A manifest must contain at least one container."
        )

    manifest.status = FreightManifest.Status.SUBMITTED
    manifest.submitted_at = timezone.now()

    manifest.save(
        update_fields=[
            "status",
            "submitted_at",
            "updated_at",
        ]
    )

    return manifest


@transaction.atomic
def record_manifest_arrival(manifest_id):
    manifest = FreightManifest.objects.select_for_update().get(pk=manifest_id)

    if manifest.status != FreightManifest.Status.SUBMITTED:
        raise ValidationError("Only submitted manifests can be marked as arrived.")

    now = timezone.now()

    manifest.status = FreightManifest.Status.ARRIVED
    manifest.actual_arrival = now
    manifest.save(update_fields=["status", "actual_arrival", "updated_at"])

    Wagon.objects.filter(
        manifest=manifest,
        status=Wagon.Status.REGISTERED,
    ).update(
        status=Wagon.Status.ARRIVED,
        updated_at=now,
    )

    Container.objects.filter(
        manifest=manifest,
        status=Container.Status.REGISTERED,
    ).update(
        status=Container.Status.ARRIVED,
        updated_at=now,
    )

    return manifest


@transaction.atomic
def start_manifest_processing(manifest_id):
    """
    Move an arrived manifest into processing.
    """

    manifest = FreightManifest.objects.select_for_update().get(
        pk=manifest_id
    )

    if manifest.status != FreightManifest.Status.ARRIVED:
        raise ValidationError(
            "Only arrived manifests can enter processing."
        )

    manifest.status = FreightManifest.Status.PROCESSING

    manifest.save(
        update_fields=[
            "status",
            "updated_at",
        ]
    )

    return manifest
