
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import permission_required
from freight.models import Container

from .forms import GateReleaseForm
from .models import GatePass, GateRelease
from .services import check_container_clearance, issue_gate_pass, release_container


@login_required
@permission_required("gate.view_pass")
def dashboard(request):
    containers = (
        Container.objects
        .filter(status=Container.Status.IN_YARD)
        .select_related("manifest")
        .order_by("container_number")
    )

    container_data = [
        {
            "container": container,
            "errors": check_container_clearance(container),
        }
        for container in containers
    ]

    gate_passes = (
        GatePass.objects
        .select_related("container", "issued_by")
        .order_by("-issued_at")
    )

    releases = (
        GateRelease.objects
        .select_related("container", "released_by", "gate_pass")
        .order_by("-released_at")[:20]
    )

    return render(
        request,
        "gate/dashboard.html",
        {
            "container_data": container_data,
            "gate_passes": gate_passes,
            "releases": releases,
        },
    )


@login_required
@permission_required("gate.issue_pass")
def pass_issue(request, container_id):
    container = get_object_or_404(
        Container,
        pk=container_id,
        status=Container.Status.IN_YARD,
    )

    if request.method == "POST":
        try:
            gate_pass = issue_gate_pass(container.pk, request.user)
        except ValidationError as exc:
            messages.error(request, " ".join(exc.messages))
        else:
            messages.success(
                request,
                f"Gate pass {gate_pass.pass_number} issued successfully.",
            )

        return redirect("gate:dashboard")

    errors = check_container_clearance(container)

    return render(
        request,
        "gate/pass_confirm.html",
        {"container": container, "errors": errors},
    )


@login_required
@permission_required("gate.release_container")
def container_release(request, pass_id):
    gate_pass = get_object_or_404(
        GatePass.objects.select_related("container"),
        pk=pass_id,
    )

    if request.method == "POST":
        form = GateReleaseForm(request.POST)

        if form.is_valid():
            try:
                release_container(
                    gate_pass_id=gate_pass.pk,
                    user=request.user,
                    vehicle_registration=form.cleaned_data["vehicle_registration"],
                    driver_name=form.cleaned_data["driver_name"],
                    release_notes=form.cleaned_data["release_notes"],
                )
            except ValidationError as exc:
                form.add_error(None, " ".join(exc.messages))
            else:
                messages.success(
                    request,
                    f"Container {gate_pass.container.container_number} released successfully.",
                )
                return redirect("gate:dashboard")
    else:
        form = GateReleaseForm()

    return render(
        request,
        "gate/release_form.html",
        {"gate_pass": gate_pass, "form": form},
    )
