
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from freight.models import Container, FreightManifest

from .models import SecurityHold, SecurityInspection


@transaction.atomic
def record_security_inspection(
    container_id,
    inspection_type,
    outcome,
    user,
    findings="",
):
    container = (
        Container.objects.select_for_update()
        .select_related("manifest")
        .get(pk=container_id)
    )

    if container.manifest.status != FreightManifest.Status.PROCESSING:
        raise ValidationError(
            "Security inspections require a processing freight manifest."
        )

    if container.status != Container.Status.IN_YARD:
        raise ValidationError(
            "The container must be in the yard before security inspection."
        )

    if inspection_type not in SecurityInspection.InspectionType.values:
        raise ValidationError("Invalid security inspection type.")

    if outcome not in SecurityInspection.Outcome.values:
        raise ValidationError("Invalid security inspection outcome.")

    findings = (findings or "").strip()

    if outcome in (
        SecurityInspection.Outcome.FLAGGED,
        SecurityInspection.Outcome.FAILED,
    ) and not findings:
        raise ValidationError(
            "Findings are required for flagged or failed inspections."
        )

    inspection = SecurityInspection(
        container=container,
        inspection_type=inspection_type,
        outcome=outcome,
        findings=findings,
        inspected_by=user,
        inspected_at=(
            timezone.now()
            if outcome != SecurityInspection.Outcome.PENDING
            else None
        ),
    )

    inspection.full_clean()
    inspection.save()

    return inspection


@transaction.atomic
def place_security_hold(container_id, reason, user):
    container = Container.objects.select_for_update().get(pk=container_id)

    if container.status in (
        Container.Status.DEPARTED,
        Container.Status.CANCELLED,
    ):
        raise ValidationError(
            "A security hold cannot be placed on a departed or cancelled container."
        )

    reason = (reason or "").strip()

    if len(reason) < 5:
        raise ValidationError(
            "A security hold reason must contain at least five characters."
        )

    hold = SecurityHold(
        container=container,
        reason=reason,
        imposed_by=user,
        status=SecurityHold.Status.ACTIVE,
    )

    hold.full_clean()
    hold.save()

    return hold


@transaction.atomic
def release_security_hold(hold_id, user, resolution_notes):
    hold = (
        SecurityHold.objects.select_for_update()
        .select_related("container")
        .get(pk=hold_id)
    )

    if hold.status != SecurityHold.Status.ACTIVE:
        raise ValidationError(
            "Only active security holds can be released."
        )

    resolution_notes = (resolution_notes or "").strip()

    if not resolution_notes:
        raise ValidationError(
            "Resolution notes are required before releasing a security hold."
        )

    if hold.container.status in (
        Container.Status.DEPARTED,
        Container.Status.CANCELLED,
    ):
        raise ValidationError(
            "A security hold cannot be released for a departed or cancelled container."
        )

    hold.status = SecurityHold.Status.RELEASED
    hold.resolved_by = user
    hold.resolution_notes = resolution_notes
    hold.resolved_at = timezone.now()

    hold.full_clean()
    hold.save(
        update_fields=[
            "status",
            "resolved_by",
            "resolution_notes",
            "resolved_at",
        ]
    )

    return hold
