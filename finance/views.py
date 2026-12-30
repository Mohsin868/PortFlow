
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from accounts.decorators import permission_required
from accounts.permissions import user_has_permission
from customs.models import CustomsDeclaration

from .forms import InvoiceForm, PaymentForm, PaymentVerificationForm
from .models import Invoice, Payment
from .services import create_invoice, record_payment, verify_payment


@login_required
@permission_required("finance.view_invoice")
def invoice_list(request):
    invoices = (
        Invoice.objects
        .select_related("declaration", "created_by")
        .order_by("-created_at")
    )

    return render(
        request,
        "finance/invoice_list.html",
        {"invoices": invoices},
    )


@login_required
@permission_required("finance.create_invoice")
def invoice_create(request, declaration_id):
    declaration = get_object_or_404(
        CustomsDeclaration.objects.select_related("container"),
        pk=declaration_id,
        status=CustomsDeclaration.Status.APPROVED,
    )

    if hasattr(declaration, "invoice"):
        messages.info(request, "An invoice already exists for this declaration.")
        return redirect(
            "customs:declaration_detail",
            pk=declaration.pk,
        )

    if request.method == "POST":
        form = InvoiceForm(request.POST)

        if form.is_valid():
            try:
                invoice = create_invoice(
                    declaration_id=declaration.pk,
                    user=request.user,
                    due_date=form.cleaned_data["due_date"],
                    notes=form.cleaned_data["notes"],
                )

                messages.success(
                    request,
                    f"Invoice {invoice.invoice_number} created successfully.",
                )

                return redirect("finance:invoice_detail", pk=invoice.pk)

            except ValidationError as exc:
                form.add_error(None, exc)

    else:
        form = InvoiceForm()

    return render(
        request,
        "finance/invoice_form.html",
        {
            "form": form,
            "declaration": declaration,
        },
    )


@login_required
@permission_required("finance.view_invoice")
def invoice_detail(request, pk):
    invoice = get_object_or_404(
        Invoice.objects
        .select_related("declaration", "created_by")
        .prefetch_related("payments"),
        pk=pk,
    )

    payments = invoice.payments.select_related("recorded_by")

    verified_total = sum(
        (
            payment.amount
            for payment in payments
            if payment.status == Payment.Status.VERIFIED
        ),
        start=invoice.total_amount - invoice.total_amount,
    )

    outstanding = invoice.total_amount - verified_total

    return render(
        request,
        "finance/invoice_detail.html",
        {
            "invoice": invoice,
            "payments": payments,
            "verified_total": verified_total,
            "outstanding": outstanding,
            "can_record_payment": user_has_permission(
                request.user,
                "finance.record_payment",
            ),
            "can_verify_payment": user_has_permission(
                request.user,
                "finance.verify_payment",
            ),
        },
    )


@login_required
@permission_required("finance.view_payment")
def payment_list(request):
    payments = (
        Payment.objects
        .select_related("invoice", "recorded_by")
        .order_by("-created_at")
    )

    return render(
        request,
        "finance/payment_list.html",
        {"payments": payments},
    )


@login_required
@permission_required("finance.record_payment")
def payment_create(request, invoice_id):
    invoice = get_object_or_404(Invoice, pk=invoice_id)

    if request.method == "POST":
        form = PaymentForm(request.POST)

        if form.is_valid():
            try:
                payment = record_payment(
                    invoice_id=invoice.pk,
                    reference_number=form.cleaned_data["reference_number"],
                    amount=form.cleaned_data["amount"],
                    payment_method=form.cleaned_data["payment_method"],
                    payment_date=form.cleaned_data["payment_date"],
                    user=request.user,
                    notes=form.cleaned_data["notes"],
                )

                messages.success(
                    request,
                    "Payment recorded and submitted for verification.",
                )

                return redirect(
                    "finance:invoice_detail",
                    pk=invoice.pk,
                )

            except ValidationError as exc:
                form.add_error(None, exc)

    else:
        form = PaymentForm(
            initial={"payment_date": timezone.localdate()}
        )

    return render(
        request,
        "finance/payment_form.html",
        {
            "form": form,
            "invoice": invoice,
        },
    )


@login_required
@permission_required("finance.verify_payment")
def payment_verify(request, pk):
    payment = get_object_or_404(
        Payment.objects.select_related("invoice", "recorded_by"),
        pk=pk,
    )

    if payment.status != Payment.Status.PENDING:
        messages.info(request, "This payment has already been reviewed.")
        return redirect(
            "finance:invoice_detail",
            pk=payment.invoice_id,
        )

    if request.method == "POST":
        form = PaymentVerificationForm(request.POST)

        if form.is_valid():
            try:
                verify_payment(
                    payment_id=payment.pk,
                    user=request.user,
                    decision=form.cleaned_data["decision"],
                    notes=form.cleaned_data["notes"],
                )

                messages.success(
                    request,
                    "Payment verification decision recorded.",
                )

                return redirect(
                    "finance:invoice_detail",
                    pk=payment.invoice_id,
                )

            except ValidationError as exc:
                form.add_error(None, exc)

    else:
        form = PaymentVerificationForm()

    return render(
        request,
        "finance/payment_verify.html",
        {
            "form": form,
            "payment": payment,
        },
    )
