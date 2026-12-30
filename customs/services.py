
from decimal import Decimal, ROUND_HALF_UP

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from .models import (
    CustomsDeclaration,
    CustomsDuty,
    CustomsHold,
)


@transaction.atomic
def submit_declaration(declaration_id):
    declaration = (
        CustomsDeclaration.objects
        .select_for_update()
        .get(pk=declaration_id)
    )

    if declaration.status != CustomsDeclaration.Status.DRAFT:
        raise ValidationError(
            "Only draft declarations can be submitted."
        )

    declaration.status = CustomsDeclaration.Status.SUBMITTED
    declaration.submitted_at = timezone.now()

    declaration.save(
        update_fields=[
            "status",
            "submitted_at",
            "updated_at",
        ]
    )

    return declaration


@transaction.atomic
def start_declaration_review(declaration_id):
    declaration = (
        CustomsDeclaration.objects
        .select_for_update()
        .get(pk=declaration_id)
    )

    if declaration.status != CustomsDeclaration.Status.SUBMITTED:
        raise ValidationError(
            "Only submitted declarations can enter review."
        )

    declaration.status = CustomsDeclaration.Status.UNDER_REVIEW

    declaration.save(
        update_fields=["status", "updated_at"]
    )

    return declaration


@transaction.atomic
def approve_declaration(declaration_id):
    declaration = (
        CustomsDeclaration.objects
        .select_for_update()
        .get(pk=declaration_id)
    )

    if declaration.status != CustomsDeclaration.Status.UNDER_REVIEW:
        raise ValidationError(
            "Only declarations under review can be approved."
        )

    inspections = declaration.inspections.all()

    if not inspections.exists():
        raise ValidationError(
            "At least one customs inspection is required."
        )

    if inspections.exclude(outcome="passed").exists():
        raise ValidationError(
            "All customs inspections must pass before approval."
        )

    if declaration.holds.filter(
        status=CustomsHold.Status.ACTIVE
    ).exists():
        raise ValidationError(
            "An active customs hold prevents approval."
        )

    declaration.status = CustomsDeclaration.Status.APPROVED

    declaration.save(
        update_fields=["status", "updated_at"]
    )

    return declaration


@transaction.atomic
def assess_customs_duty(
    declaration_id,
    duty_type,
    taxable_amount,
    rate_percent,
    user,
    notes="",
):
    declaration = (
        CustomsDeclaration.objects
        .select_for_update()
        .get(pk=declaration_id)
    )

    if declaration.status not in [
        CustomsDeclaration.Status.UNDER_REVIEW,
        CustomsDeclaration.Status.APPROVED,
    ]:
        raise ValidationError(
            "Duties can only be assessed for declarations under review or approved."
        )

    try:
        taxable_amount = Decimal(str(taxable_amount))
        rate_percent = Decimal(str(rate_percent))
    except (TypeError, ValueError):
        raise ValidationError(
            "Taxable amount and rate must be valid numbers."
        )

    if not taxable_amount.is_finite() or not rate_percent.is_finite():
        raise ValidationError(
            "Taxable amount and rate must be finite numbers."
        )

    if taxable_amount < 0:
        raise ValidationError(
            "Taxable amount cannot be negative."
        )

    if rate_percent < 0 or rate_percent > 100:
        raise ValidationError(
            "Duty rate must be between 0 and 100 percent."
        )

    valid_duty_types = [
        choice[0] for choice in CustomsDuty.DutyType.choices
    ]

    if duty_type not in valid_duty_types:
        raise ValidationError(
            "Select a valid customs duty type."
        )

    amount = (
        taxable_amount * rate_percent / Decimal("100")
    ).quantize(
        Decimal("0.01"),
        rounding=ROUND_HALF_UP,
    )

    duty = CustomsDuty(
        declaration=declaration,
        duty_type=duty_type,
        taxable_amount=taxable_amount,
        rate_percent=rate_percent,
        amount=amount,
        currency=declaration.currency,
        assessed_by=user,
        notes=notes.strip() if notes else "",
    )

    duty.full_clean()
    duty.save()

    return duty


@transaction.atomic
def place_customs_hold(declaration_id, reason, user):
    declaration = (
        CustomsDeclaration.objects
        .select_for_update()
        .get(pk=declaration_id)
    )

    if declaration.status == CustomsDeclaration.Status.REJECTED:
        raise ValidationError(
            "A rejected declaration cannot receive a new hold."
        )

    if not reason or not reason.strip():
        raise ValidationError(
            "A reason is required for a customs hold."
        )

    return CustomsHold.objects.create(
        declaration=declaration,
        reason=reason.strip(),
        imposed_by=user,
    )


@transaction.atomic
def release_customs_hold(hold_id, user, resolution_notes):
    hold = (
        CustomsHold.objects
        .select_for_update()
        .get(pk=hold_id)
    )

    if hold.status != CustomsHold.Status.ACTIVE:
        raise ValidationError(
            "Only active customs holds can be released."
        )

    if not resolution_notes or not resolution_notes.strip():
        raise ValidationError(
            "Resolution notes are required."
        )

    hold.status = CustomsHold.Status.RELEASED
    hold.resolved_by = user
    hold.resolution_notes = resolution_notes.strip()
    hold.resolved_at = timezone.now()

    hold.save(
        update_fields=[
            "status",
            "resolved_by",
            "resolution_notes",
            "resolved_at",
        ]
    )

    return hold
