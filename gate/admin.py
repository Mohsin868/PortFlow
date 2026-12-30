
from django.contrib import admin

from .models import GatePass, GateRelease


@admin.register(GatePass)
class GatePassAdmin(admin.ModelAdmin):
    list_display = (
        "pass_number",
        "container",
        "status",
        "issued_by",
        "issued_at",
        "valid_until",
    )
    list_filter = ("status", "issued_at")
    search_fields = (
        "pass_number",
        "container__container_number",
    )
    readonly_fields = ("issued_at",)


@admin.register(GateRelease)
class GateReleaseAdmin(admin.ModelAdmin):
    list_display = (
        "container",
        "gate_pass",
        "status",
        "released_by",
        "vehicle_registration",
        "released_at",
    )
    list_filter = ("status", "released_at")
    search_fields = (
        "container__container_number",
        "gate_pass__pass_number",
        "vehicle_registration",
        "driver_name",
    )
    readonly_fields = ("released_at",)
