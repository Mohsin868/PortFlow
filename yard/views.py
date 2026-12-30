
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import redirect, render

from accounts.decorators import permission_required
from .forms import ContainerAssignmentForm
from .models import Yard
from .services import assign_container_to_slot, get_yard_capacity


@login_required
@permission_required("yard.view_yard")
def dashboard(request):
    yards = Yard.objects.filter(
        is_active=True
    ).prefetch_related(
        "zones__slots"
    )

    yard_data = []

    for yard in yards:
        capacity = get_yard_capacity(yard)

        yard_data.append({
            "yard": yard,
            "capacity": capacity,
        })

    return render(
        request,
        "yard/dashboard.html",
        {
            "yard_data": yard_data,
        },
    )


@login_required
@permission_required("yard.assign_container")
def assign_container(request):
    if request.method == "POST":
        form = ContainerAssignmentForm(request.POST)

        if form.is_valid():
            container = form.cleaned_data["container"]
            slot = form.cleaned_data["slot"]

            try:
                assign_container_to_slot(
                    container.id,
                    slot.id,
                )

                messages.success(
                    request,
                    f"Container {container.container_number} "
                    f"successfully assigned to {slot.code}.",
                )

                return redirect("yard:dashboard")

            except ValidationError as error:
                form.add_error(None, error)

    else:
        form = ContainerAssignmentForm()

    return render(
        request,
        "yard/assign_container.html",
        {
            "form": form,
        },
    )
