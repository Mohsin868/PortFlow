
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from accounts.decorators import permission_required

from .forms import ContainerForm, FreightManifestForm, WagonForm
from .models import FreightManifest

from django.core.exceptions import ValidationError
from django.views.decorators.http import require_POST

from .services import submit_manifest, record_manifest_arrival, start_manifest_processing


@login_required
@permission_required("freight.view_manifest")
def manifest_list(request):
    manifests = FreightManifest.objects.select_related(
        "created_by"
    ).all()

    return render(
        request,
        "freight/manifest_list.html",
        {"manifests": manifests},
    )


@login_required
@permission_required("freight.create_manifest")
def manifest_create(request):
    if request.method == "POST":
        form = FreightManifestForm(request.POST)

        if form.is_valid():
            manifest = form.save(commit=False)
            manifest.created_by = request.user
            manifest.save()

            messages.success(
                request,
                f"Manifest {manifest.manifest_number} created successfully.",
            )

            return redirect(
                "freight:manifest_detail",
                pk=manifest.pk,
            )
    else:
        form = FreightManifestForm()

    return render(
        request,
        "freight/manifest_form.html",
        {"form": form},
    )


@login_required
@permission_required("freight.view_manifest")
def manifest_detail(request, pk):
    manifest = get_object_or_404(
        FreightManifest.objects.select_related(
            "created_by"
        ).prefetch_related(
            "wagons",
            "containers",
        ),
        pk=pk,
    )

    return render(
        request,
        "freight/manifest_detail.html",
        {"manifest": manifest},
    )


@login_required
@permission_required("freight.manage_wagon")
def wagon_create(request, pk):
    manifest = get_object_or_404(
        FreightManifest,
        pk=pk,
    )

    if manifest.status != FreightManifest.Status.DRAFT:
        messages.error(
            request,
            "Wagons can only be added to draft manifests.",
        )
        return redirect(
            "freight:manifest_detail",
            pk=manifest.pk,
        )

    if request.method == "POST":
        form = WagonForm(request.POST)

        if form.is_valid():
            wagon = form.save(commit=False)
            wagon.manifest = manifest
            wagon.save()

            messages.success(
                request,
                f"Wagon {wagon.wagon_number} added successfully.",
            )

            return redirect(
                "freight:manifest_detail",
                pk=manifest.pk,
            )
    else:
        form = WagonForm()

    return render(
        request,
        "freight/wagon_form.html",
        {
            "form": form,
            "manifest": manifest,
        },
    )


@login_required
@permission_required("freight.manage_container")
def container_create(request, pk):
    manifest = get_object_or_404(
        FreightManifest,
        pk=pk,
    )

    if manifest.status != FreightManifest.Status.DRAFT:
        messages.error(
            request,
            "Containers can only be added to draft manifests.",
        )
        return redirect(
            "freight:manifest_detail",
            pk=manifest.pk,
        )

    if request.method == "POST":
        form = ContainerForm(
            request.POST,
            manifest=manifest,
        )

        if form.is_valid():
            container = form.save(commit=False)
            container.manifest = manifest

            # Validate the container after assigning its manifest.
            container.full_clean()
            container.save()

            messages.success(
                request,
                f"Container {container.container_number} added successfully.",
            )

            return redirect(
                "freight:manifest_detail",
                pk=manifest.pk,
            )
    else:
        form = ContainerForm(
            manifest=manifest,
        )

    return render(
        request,
        "freight/container_form.html",
        {
            "form": form,
            "manifest": manifest,
        },
    )


@login_required
@permission_required("freight.submit_manifest")
@require_POST
def manifest_submit(request, pk):

    manifest = get_object_or_404(
        FreightManifest,
        pk=pk,
    )

    try:
        submit_manifest(manifest.pk)

    except ValidationError as error:
        messages.error(
            request,
            " ".join(error.messages),
        )

    else:
        messages.success(
            request,
            f"Manifest {manifest.manifest_number} submitted successfully.",
        )

    return redirect(
        "freight:manifest_detail",
        pk=manifest.pk,
    )

@login_required
@permission_required("freight.record_arrival")
@require_POST
def manifest_arrival(request, pk):
    manifest = get_object_or_404(
        FreightManifest,
        pk=pk,
    )

    try:
        record_manifest_arrival(manifest.pk)

    except ValidationError as error:
        messages.error(
            request,
            " ".join(error.messages),
        )

    else:
        messages.success(
            request,
            f"Manifest {manifest.manifest_number} marked as arrived successfully.",
        )

    return redirect(
        "freight:manifest_detail",
        pk=manifest.pk,
    )


@login_required
@permission_required("freight.start_processing")
@require_POST
def manifest_start_processing(request, pk):
    manifest = get_object_or_404(
        FreightManifest,
        pk=pk,
    )

    try:
        start_manifest_processing(manifest.pk)

    except ValidationError as error:
        messages.error(
            request,
            " ".join(error.messages),
        )

    else:
        messages.success(
            request,
            f"Manifest {manifest.manifest_number} processing started successfully.",
        )

    return redirect(
        "freight:manifest_detail",
        pk=manifest.pk,
    )