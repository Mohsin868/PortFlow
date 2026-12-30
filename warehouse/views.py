
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from accounts.decorators import permission_required
from accounts.permissions import user_has_permission

from .forms import WarehouseReceiptForm
from .models import StorageLocation, WarehouseReceipt
from .services import receive_container, store_container


@login_required
@permission_required("warehouse.view_inventory")
def dashboard(request):
    locations = (
        StorageLocation.objects
        .select_related("zone__warehouse")
        .order_by("zone__warehouse__name", "zone__code", "location_code")
    )

    receipts = (
        WarehouseReceipt.objects
        .select_related(
            "container",
            "storage_location__zone__warehouse",
            "received_by",
        )
        .order_by("-received_at")
    )

    return render(
        request,
        "warehouse/dashboard.html",
        {
            "locations": locations,
            "receipts": receipts,
            "can_receive_container": user_has_permission(
                request.user,
                "warehouse.receive_container",
            ),
            "can_store_container": user_has_permission(
                request.user,
                "warehouse.store_container",
            ),
        },
    )


@login_required
@permission_required("warehouse.receive_container")
def receipt_create(request):
    if request.method == "POST":
        form = WarehouseReceiptForm(request.POST)

        if form.is_valid():
            try:
                receipt = receive_container(
                    container_id=form.cleaned_data["container"].pk,
                    storage_location_id=(
                        form.cleaned_data["storage_location"].pk
                    ),
                    user=request.user,
                    notes=form.cleaned_data["notes"],
                )

                messages.success(
                    request,
                    f"Container {receipt.container.container_number} "
                    "received successfully.",
                )

                return redirect("warehouse:dashboard")

            except ValidationError as exc:
                form.add_error(None, exc)

    else:
        form = WarehouseReceiptForm()

    return render(
        request,
        "warehouse/receipt_form.html",
        {"form": form},
    )


@login_required
@permission_required("warehouse.store_container")
@require_POST
def receipt_store(request, pk):
    receipt = get_object_or_404(WarehouseReceipt, pk=pk)

    try:
        store_container(receipt.pk)

        messages.success(
            request,
            f"Container {receipt.container.container_number} "
            "marked as stored.",
        )

    except ValidationError as exc:
        messages.error(request, exc.messages)

    return redirect("warehouse:dashboard")
