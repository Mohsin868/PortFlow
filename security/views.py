
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import permission_required
from accounts.permissions import user_has_permission
from freight.models import Container

from .forms import (
    SecurityInspectionForm,
    SecurityHoldForm,
    SecurityHoldReleaseForm,
)
from .models import SecurityHold, SecurityInspection
from .services import (
    record_security_inspection,
    place_security_hold,
    release_security_hold,
)


@login_required
@permission_required("security.view_clearance")
def dashboard(request):
    inspections = (
        SecurityInspection.objects
        .select_related("container", "inspected_by")
        .order_by("-created_at")
    )

    holds = (
        SecurityHold.objects
        .select_related("container", "imposed_by", "resolved_by")
        .order_by("-imposed_at")
    )

    containers = Container.objects.select_related(
        "manifest"
    ).order_by("-created_at")

    return render(
        request,
        "security/dashboard.html",
        {
            "inspections": inspections,
            "holds": holds,
            "containers": containers,
            "can_perform_security_check": user_has_permission(
                request.user,
                "security.perform_security_check",
            ),
            "can_manage_holds": user_has_permission(
                request.user,
                "security.manage_holds",
            ),
        },
    )


@login_required
@permission_required("security.perform_security_check")
def inspection_create(request):
    form = SecurityInspectionForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data

        try:
            inspection = record_security_inspection(
                container_id=data["container"].pk,
                inspection_type=data["inspection_type"],
                outcome=data["outcome"],
                user=request.user,
                findings=data["findings"],
            )

            messages.success(
                request,
                f"Security inspection recorded for "
                f"{inspection.container.container_number}.",
            )
            return redirect("security:dashboard")

        except ValidationError as exc:
            form.add_error(None, exc)

    return render(
        request,
        "security/inspection_form.html",
        {"form": form},
    )


@login_required
@permission_required("security.manage_holds")
def hold_create(request):
    form = SecurityHoldForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data

        try:
            hold = place_security_hold(
                container_id=data["container"].pk,
                reason=data["reason"],
                user=request.user,
            )

            messages.success(
                request,
                f"Security hold placed on "
                f"{hold.container.container_number}.",
            )
            return redirect("security:dashboard")

        except ValidationError as exc:
            form.add_error(None, exc)

    return render(
        request,
        "security/hold_form.html",
        {"form": form},
    )


@login_required
@permission_required("security.manage_holds")
def hold_release(request, pk):
    hold = get_object_or_404(
        SecurityHold.objects.select_related("container"),
        pk=pk,
    )

    if request.method != "POST":
        return redirect("security:dashboard")

    form = SecurityHoldReleaseForm(request.POST)

    if form.is_valid():
        try:
            release_security_hold(
                hold_id=hold.pk,
                user=request.user,
                resolution_notes=form.cleaned_data["resolution_notes"],
            )

            messages.success(
                request,
                f"Security hold released for "
                f"{hold.container.container_number}.",
            )

        except ValidationError as exc:
            messages.error(request, exc.messages)

    else:
        messages.error(
            request,
            "Resolution notes are required to release a security hold.",
        )

    return redirect("security:dashboard")
