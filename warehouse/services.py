
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Sum

from customs.models import CustomsDeclaration, CustomsHold
from freight.models import Container, FreightManifest

from .models import StorageLocation, WarehouseReceipt


@transaction.atomic
def receive_container(container_id, storage_location_id, user, notes=""):
    container = (
        Container.objects
        .select_for_update()
        .select_related("manifest")
        .get(pk=container_id)
    )

    if container.manifest.status != FreightManifest.Status.PROCESSING:
        raise ValidationError(
            "Only containers in a processing manifest can enter a warehouse."
        )

    if container.status != Container.Status.IN_YARD:
        raise ValidationError(
            "The container must first be assigned to the yard."
        )

    if container.yard_slot_id is None:
        raise ValidationError(
            "The container must have an assigned yard slot before warehouse receipt."
        )

    try:
        declaration = container.customs_declaration
    except CustomsDeclaration.DoesNotExist:
        raise ValidationError(
            "An approved customs declaration is required."
        )

    if declaration.status != CustomsDeclaration.Status.APPROVED:
        raise ValidationError(
            "Customs approval is required before warehouse receipt."
        )

    if declaration.holds.filter(
        status=CustomsHold.Status.ACTIVE
    ).exists():
        raise ValidationError(
            "This container has an active customs hold and cannot enter warehouse processing."
        )

    if WarehouseReceipt.objects.filter(
        container=container
    ).exists():
        raise ValidationError(
            "This container already has a warehouse receipt."
        )

    location = (
        StorageLocation.objects
        .select_for_update()
        .select_related("zone__warehouse")
        .get(pk=storage_location_id)
    )

    if not location.is_active:
        raise ValidationError("This storage location is inactive.")

    if not location.zone.is_active:
        raise ValidationError("This warehouse zone is inactive.")

    if not location.zone.warehouse.is_active:
        raise ValidationError("This warehouse is inactive.")

    if location.status in (
        StorageLocation.Status.BLOCKED,
        StorageLocation.Status.MAINTENANCE,
    ):
        raise ValidationError(
            "This storage location is blocked or under maintenance."
        )

    reserved_weight = location.receipts.filter(
        status__in=[
            WarehouseReceipt.Status.RECEIVED,
            WarehouseReceipt.Status.STORED,
        ]
    ).aggregate(
        total=Sum("container__gross_weight_tons")
    )["total"] or Decimal("0.00")

    available_capacity = location.capacity_tons - reserved_weight

    if container.gross_weight_tons > available_capacity:
        raise ValidationError(
            f"Insufficient storage capacity. "
            f"Available: {available_capacity} tons."
        )

    receipt = WarehouseReceipt(
        container=container,
        storage_location=location,
        received_by=user,
        notes=notes,
        status=WarehouseReceipt.Status.RECEIVED,
    )

    receipt.full_clean()
    receipt.save()

    location.status = StorageLocation.Status.OCCUPIED
    location.save(update_fields=["status"])

    return receipt


@transaction.atomic
def store_container(receipt_id):
    receipt = (
        WarehouseReceipt.objects
        .select_for_update()
        .select_related("storage_location")
        .get(pk=receipt_id)
    )

    if receipt.status != WarehouseReceipt.Status.RECEIVED:
        raise ValidationError(
            "Only received containers can be marked as stored."
        )

    receipt.status = WarehouseReceipt.Status.STORED
    receipt.save(update_fields=["status", "updated_at"])

    return receipt
