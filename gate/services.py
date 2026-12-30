
import uuid
from datetime import timedelta

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from freight.models import Container
from customs.models import CustomsDeclaration, CustomsHold
from finance.models import Invoice, Payment
from warehouse.models import WarehouseReceipt
from security.models import SecurityInspection, SecurityHold

from .models import GatePass, GateRelease


def check_container_clearance(container):
    """
    Independently verify all mandatory conditions
    before issuing a gate pass.
    """

    errors = []

    if container.status != Container.Status.IN_YARD:
        errors.append("Container must be in the yard.")

    if container.manifest.status != container.manifest.Status.PROCESSING:
        errors.append("Freight manifest must be processing.")

    declaration = (
        CustomsDeclaration.objects
        .filter(container=container)
        .first()
    )

    if not declaration:
        errors.append("Customs declaration is missing.")
    else:
        if declaration.status != CustomsDeclaration.Status.APPROVED:
            errors.append("Customs declaration is not approved.")

        if CustomsHold.objects.filter(
            declaration=declaration,
            status=CustomsHold.Status.ACTIVE,
        ).exists():
            errors.append("An active Customs hold exists.")

        if not declaration.duties.exists():
            errors.append("Customs duty assessment is missing.")

        invoice = Invoice.objects.filter(
            declaration=declaration
        ).first()

        if not invoice:
            errors.append("Finance invoice is missing.")
        else:
            if invoice.status != Invoice.Status.PAID:
                errors.append("Invoice is not fully paid.")

            verified_total = (
                Payment.objects.filter(
                    invoice=invoice,
                    status=Payment.Status.VERIFIED,
                ).values_list("amount", flat=True)
            )

            total_verified = sum(verified_total)

            if total_verified < invoice.total_amount:
                errors.append("Verified payments do not cover the invoice.")

    receipt = WarehouseReceipt.objects.filter(
        container=container
    ).first()

    if not receipt:
        errors.append("Warehouse receipt is missing.")
    elif receipt.status != WarehouseReceipt.Status.STORED:
        errors.append("Container is not stored in the warehouse.")

    if not SecurityInspection.objects.filter(
        container=container,
        outcome=SecurityInspection.Outcome.PASSED,
    ).exists():
        errors.append("No passed Security inspection exists.")

    if SecurityHold.objects.filter(
        container=container,
        status=SecurityHold.Status.ACTIVE,
    ).exists():
        errors.append("An active Security hold exists.")

    return errors


@transaction.atomic
def issue_gate_pass(container_id, user):
    container = (
        Container.objects
        .select_for_update()
        .select_related("manifest")
        .get(pk=container_id)
    )

    errors = check_container_clearance(container)

    if errors:
        raise ValidationError(errors)

    if GatePass.objects.filter(
        container=container
    ).exists():
        raise ValidationError(
            "A gate pass has already been issued for this container."
        )

    return GatePass.objects.create(
        container=container,
        pass_number=f"PF-GATE-{uuid.uuid4().hex[:12].upper()}",
        issued_by=user,
        valid_until=timezone.now() + timedelta(hours=24),
    )


@transaction.atomic
def release_container(gate_pass_id, user, vehicle_registration,
                      driver_name, release_notes=""):

    gate_pass = (
        GatePass.objects
        .select_for_update()
        .select_related("container__manifest")
        .get(pk=gate_pass_id)
    )

    container = (
        Container.objects
        .select_for_update()
        .get(pk=gate_pass.container_id)
    )

    if gate_pass.status != GatePass.Status.ISSUED:
        raise ValidationError("Gate pass is not active.")

    if gate_pass.valid_until <= timezone.now():
        raise ValidationError("Gate pass has expired.")

    if container.status != Container.Status.IN_YARD:
        raise ValidationError("Container is no longer in the yard.")

    errors = check_container_clearance(container)

    if errors:
        raise ValidationError(errors)

    vehicle_registration = vehicle_registration.strip()
    driver_name = driver_name.strip()

    if len(vehicle_registration) < 3:
        raise ValidationError("Enter a valid vehicle registration.")

    if len(driver_name) < 2:
        raise ValidationError("Enter a valid driver name.")

    release = GateRelease.objects.create(
        gate_pass=gate_pass,
        container=container,
        released_by=user,
        vehicle_registration=vehicle_registration,
        driver_name=driver_name,
        release_notes=release_notes,
    )

    gate_pass.status = GatePass.Status.USED
    gate_pass.save(update_fields=["status"])

    container.status = Container.Status.DEPARTED
    container.save(update_fields=["status", "updated_at"])

    return release
