
from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from customs.models import CustomsDeclaration, CustomsDuty

from .models import Invoice, Payment, PaymentVerification


def get_payment_totals(invoice):
    totals = invoice.payments.filter(
        status=Payment.Status.VERIFIED
    ).aggregate(total=Sum("amount"))

    paid = totals["total"] or Decimal("0.00")
    outstanding = invoice.total_amount - paid

    return {
        "paid": paid,
        "outstanding": outstanding,
    }


@transaction.atomic
def create_invoice(declaration_id, user, due_date=None, notes=""):
    declaration = (
        CustomsDeclaration.objects
        .select_for_update()
        .get(pk=declaration_id)
    )

    if declaration.status != CustomsDeclaration.Status.APPROVED:
        raise ValidationError(
            "An invoice can only be created for an approved declaration."
        )

    if Invoice.objects.filter(declaration=declaration).exists():
        raise ValidationError(
            "An invoice already exists for this declaration."
        )

    duties = CustomsDuty.objects.filter(
        declaration=declaration
    )

    if not duties.exists():
        raise ValidationError(
            "At least one customs duty must be assessed before invoicing."
        )

    if duties.exclude(currency=declaration.currency).exists():
        raise ValidationError(
            "All assessed duties must use the declaration currency."
        )

    total_amount = duties.aggregate(
        total=Sum("amount")
    )["total"] or Decimal("0.00")

    if total_amount <= Decimal("0.00"):
        raise ValidationError(
            "The invoice amount must be greater than zero."
        )

    invoice = Invoice(
        declaration=declaration,
        invoice_number=f"PF-INV-{timezone.now():%Y%m%d%H%M%S%f}",
        total_amount=total_amount,
        currency=declaration.currency,
        status=Invoice.Status.ISSUED,
        created_by=user,
        issued_at=timezone.now(),
        due_date=due_date,
        notes=notes,
    )

    invoice.full_clean()
    invoice.save()

    return invoice


@transaction.atomic
def record_payment(
    invoice_id,
    reference_number,
    amount,
    payment_method,
    payment_date,
    user,
    notes="",
):
    invoice = Invoice.objects.select_for_update().get(
        pk=invoice_id
    )

    if invoice.status not in (
        Invoice.Status.ISSUED,
        Invoice.Status.PARTIALLY_PAID,
    ):
        raise ValidationError(
            "Payments cannot be recorded against this invoice."
        )

    try:
        payment_amount = Decimal(str(amount))
    except (InvalidOperation, TypeError, ValueError):
        raise ValidationError("Enter a valid payment amount.")

    if not payment_amount.is_finite() or payment_amount <= 0:
        raise ValidationError(
            "Payment amount must be greater than zero."
        )

    if Payment.objects.filter(
        reference_number=reference_number
    ).exists():
        raise ValidationError(
            "This payment reference has already been used."
        )

    totals = get_payment_totals(invoice)

    reserved = invoice.payments.filter(
        status=Payment.Status.PENDING
    ).aggregate(total=Sum("amount"))["total"] or Decimal("0.00")

    available = totals["outstanding"] - reserved

    if payment_amount > available:
        raise ValidationError(
            f"Payment exceeds the available balance of "
            f"{available:.2f} {invoice.currency}."
        )

    payment = Payment(
        invoice=invoice,
        reference_number=reference_number,
        amount=payment_amount,
        payment_method=payment_method,
        recorded_by=user,
        payment_date=payment_date,
        notes=notes,
    )

    payment.full_clean()
    payment.save()

    return payment


@transaction.atomic
def verify_payment(payment_id, user, decision, notes):
    payment = (
        Payment.objects
        .select_for_update()
        .select_related("invoice")
        .get(pk=payment_id)
    )

    invoice = Invoice.objects.select_for_update().get(
        pk=payment.invoice_id
    )

    if payment.status != Payment.Status.PENDING:
        raise ValidationError(
            "Only pending payments can be verified."
        )

    if decision not in PaymentVerification.Decision.values:
        raise ValidationError("Invalid payment verification decision.")

    if not notes or not notes.strip():
        raise ValidationError(
            "Verification notes are required."
        )

    if decision == PaymentVerification.Decision.VERIFIED:
        totals = get_payment_totals(invoice)

        if payment.amount > totals["outstanding"]:
            raise ValidationError(
                "This payment would exceed the outstanding invoice balance."
            )

    verification = PaymentVerification(
        payment=payment,
        decision=decision,
        reviewed_by=user,
        notes=notes.strip(),
    )

    verification.full_clean()
    verification.save()

    payment.status = (
        Payment.Status.VERIFIED
        if decision == PaymentVerification.Decision.VERIFIED
        else Payment.Status.REJECTED
    )

    payment.save(update_fields=["status", "updated_at"])

    if decision == PaymentVerification.Decision.VERIFIED:
        totals = get_payment_totals(invoice)

        invoice.status = (
            Invoice.Status.PAID
            if totals["outstanding"] == Decimal("0.00")
            else Invoice.Status.PARTIALLY_PAID
        )

        invoice.save(update_fields=["status", "updated_at"])

    return verification
