
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import permission_required
from accounts.permissions import user_has_permission


from .forms import (
    CustomsDeclarationForm,
    CustomsInspectionForm,
    CustomsDutyForm,
)


from .models import (
    CustomsDeclaration,
    CustomsHold,
    CustomsDuty,
)


from .services import (
    submit_declaration,
    start_declaration_review,
    approve_declaration,
    place_customs_hold,
    release_customs_hold,
    assess_customs_duty,
)


@login_required
@permission_required("customs.view_declaration")
def declaration_list(request):
    declarations = (
        CustomsDeclaration.objects
        .select_related("container", "created_by")
        .prefetch_related("holds", "inspections")
    )

    return render(
        request,
        "customs/declaration_list.html",
        {
            "declarations": declarations,
            "can_create_declaration": user_has_permission(
                request.user,
                "customs.create_declaration",
            ),
        },
    )


@login_required
@permission_required("customs.create_declaration")
def declaration_create(request):
    if request.method == "POST":
        form = CustomsDeclarationForm(request.POST)

        if form.is_valid():
            declaration = form.save(commit=False)
            declaration.created_by = request.user

            try:
                declaration.full_clean()
                declaration.save()

                messages.success(
                    request,
                    "Customs declaration created successfully.",
                )

                return redirect(
                    "customs:declaration_detail",
                    pk=declaration.pk,
                )

            except ValidationError as error:
                form.add_error(None, error)

    else:
        form = CustomsDeclarationForm()

    return render(
        request,
        "customs/declaration_form.html",
        {"form": form},
    )



@login_required
@permission_required("customs.view_declaration")
def declaration_detail(request, pk):
    declaration = get_object_or_404(
        CustomsDeclaration.objects
        .select_related("container", "created_by")
        .prefetch_related(
            "duties",
            "inspections__inspector",
            "holds__imposed_by",
            "holds__resolved_by",
        ),
        pk=pk,
    )

    has_invoice = hasattr(declaration, "invoice")

    return render(
        request,
        "customs/declaration_detail.html",
        {
            "declaration": declaration,
            "can_submit_declaration": user_has_permission(
                request.user, "customs.submit_declaration"
            ),
            "can_review_declaration": user_has_permission(
                request.user, "customs.review_inspection"
            ),
            "can_record_inspection": user_has_permission(
                request.user, "customs.record_inspection"
            ),
            "can_clear_customs": user_has_permission(
                request.user, "customs.clear_customs"
            ),
            "can_manage_holds": user_has_permission(
                request.user, "customs.manage_holds"
            ),
            "can_assess_duty": user_has_permission(
                request.user, "finance.calculate_duty"
            ),
            "can_create_invoice": (
                user_has_permission(
                    request.user, "finance.create_invoice"
                )
                and declaration.status == CustomsDeclaration.Status.APPROVED
                and not has_invoice
            ),
        },
    )


@login_required
@permission_required("customs.submit_declaration")
@require_POST
def declaration_submit(request, pk):
    try:
        submit_declaration(pk)

        messages.success(
            request,
            "Customs declaration submitted successfully.",
        )

    except ValidationError as error:
        messages.error(request, str(error))

    return redirect("customs:declaration_detail", pk=pk)


@login_required
@permission_required("customs.review_inspection")
@require_POST
def declaration_start_review(request, pk):
    try:
        start_declaration_review(pk)

        messages.success(
            request,
            "Customs declaration review started.",
        )

    except ValidationError as error:
        messages.error(request, str(error))

    return redirect("customs:declaration_detail", pk=pk)


@login_required
@permission_required("customs.record_inspection")
def inspection_create(request, pk):
    declaration = get_object_or_404(
        CustomsDeclaration,
        pk=pk,
    )

    if declaration.status != CustomsDeclaration.Status.UNDER_REVIEW:
        messages.error(
            request,
            "Inspections can only be recorded during declaration review.",
        )
        return redirect("customs:declaration_detail", pk=pk)

    if request.method == "POST":
        form = CustomsInspectionForm(request.POST)

        if form.is_valid():
            inspection = form.save(commit=False)
            inspection.declaration = declaration
            inspection.inspector = request.user

            if inspection.outcome != "pending":
                from django.utils import timezone
                inspection.inspected_at = timezone.now()

            inspection.save()

            messages.success(
                request,
                "Customs inspection recorded successfully.",
            )

            return redirect(
                "customs:declaration_detail",
                pk=pk,
            )

    else:
        form = CustomsInspectionForm()

    return render(
        request,
        "customs/inspection_form.html",
        {
            "form": form,
            "declaration": declaration,
        },
    )


@login_required
@permission_required("customs.clear_customs")
@require_POST
def declaration_approve(request, pk):
    try:
        approve_declaration(pk)

        messages.success(
            request,
            "Customs declaration approved successfully.",
        )

    except ValidationError as error:
        messages.error(request, str(error))

    return redirect("customs:declaration_detail", pk=pk)


@login_required
@permission_required("customs.manage_holds")
def hold_create(request, pk):
    declaration = get_object_or_404(
        CustomsDeclaration,
        pk=pk,
    )

    if request.method == "POST":
        reason = request.POST.get("reason", "")

        try:
            place_customs_hold(
                declaration.pk,
                reason,
                request.user,
            )

            messages.success(
                request,
                "Customs hold placed successfully.",
            )

            return redirect(
                "customs:declaration_detail",
                pk=pk,
            )

        except ValidationError as error:
            messages.error(request, str(error))

    return render(
        request,
        "customs/hold_form.html",
        {"declaration": declaration},
    )



@login_required
@permission_required("customs.manage_holds")
@require_POST
def hold_release(request, pk, hold_id):
    hold = get_object_or_404(
        CustomsHold,
        pk=hold_id,
        declaration_id=pk,
    )

    try:
        release_customs_hold(
            hold.id,
            request.user,
            request.POST.get("resolution_notes", ""),
        )

        messages.success(
            request,
            "Customs hold released successfully.",
        )

    except ValidationError as error:
        messages.error(request, str(error))

    return redirect("customs:declaration_detail", pk=pk)




@login_required
@permission_required("finance.calculate_duty")
def duty_create(request, pk):
    declaration = get_object_or_404(
        CustomsDeclaration,
        pk=pk,
    )

    if declaration.status not in [
        CustomsDeclaration.Status.UNDER_REVIEW,
        CustomsDeclaration.Status.APPROVED,
    ]:
        messages.error(
            request,
            "Duties can only be assessed for declarations under review or approved.",
        )
        return redirect(
            "customs:declaration_detail",
            pk=pk,
        )

    if request.method == "POST":
        form = CustomsDutyForm(request.POST)

        if form.is_valid():
            try:
                assess_customs_duty(
                    declaration_id=declaration.pk,
                    duty_type=form.cleaned_data["duty_type"],
                    taxable_amount=form.cleaned_data["taxable_amount"],
                    rate_percent=form.cleaned_data["rate_percent"],
                    user=request.user,
                    notes=form.cleaned_data["notes"],
                )

                messages.success(
                    request,
                    "Customs duty assessed successfully.",
                )

                return redirect(
                    "customs:declaration_detail",
                    pk=pk,
                )

            except ValidationError as error:
                form.add_error(None, error)

    else:
        form = CustomsDutyForm()

    return render(
        request,
        "customs/duty_form.html",
        {
            "form": form,
            "declaration": declaration,
        },
    )
