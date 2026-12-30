from django.contrib import admin

from .models import Container, FreightManifest, Wagon


class WagonInline(admin.TabularInline):
    model = Wagon
    extra = 0
    show_change_link = True


class ContainerInline(admin.TabularInline):
    model = Container
    extra = 0
    show_change_link = True
    fields = (
        "container_number",
        "wagon",
        "size_type",
        "container_type",
        "gross_weight_tons",
        "status",
    )


@admin.register(FreightManifest)
class FreightManifestAdmin(admin.ModelAdmin):
    list_display = (
        "manifest_number",
        "transport_mode",
        "carrier_name",
        "origin",
        "destination",
        "status",
        "expected_arrival",
        "created_by",
    )

    list_filter = (
        "transport_mode",
        "status",
        "created_at",
    )

    search_fields = (
        "manifest_number",
        "carrier_name",
        "origin",
        "destination",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
        "submitted_at",
    )

    inlines = [
        WagonInline,
        ContainerInline,
    ]


@admin.register(Wagon)
class WagonAdmin(admin.ModelAdmin):
    list_display = (
        "wagon_number",
        "manifest",
        "wagon_type",
        "sequence_number",
        "payload_capacity_tons",
        "status",
    )

    list_filter = (
        "status",
        "wagon_type",
    )

    search_fields = (
        "wagon_number",
        "manifest__manifest_number",
    )


@admin.register(Container)
class ContainerAdmin(admin.ModelAdmin):
    list_display = (
        "container_number",
        "manifest",
        "wagon",
        "size_type",
        "container_type",
        "gross_weight_tons",
        "status",
    )

    list_filter = (
        "status",
        "size_type",
        "container_type",
    )

    search_fields = (
        "container_number",
        "seal_number",
        "manifest__manifest_number",
        "origin_country",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )
