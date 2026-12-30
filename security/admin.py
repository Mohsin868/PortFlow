
from django.contrib import admin

from .models import SecurityInspection, SecurityHold


@admin.register(SecurityInspection)
class SecurityInspectionAdmin(admin.ModelAdmin):
    list_display = (
        "container",
        "inspection_type",
        "outcome",
        "inspected_by",
        "inspected_at",
    )
    list_filter = ("inspection_type", "outcome")
    search_fields = (
        "container__container_number",
        "findings",
    )
    readonly_fields = ("created_at",)


@admin.register(SecurityHold)
class SecurityHoldAdmin(admin.ModelAdmin):
    list_display = (
        "container",
        "status",
        "imposed_by",
        "imposed_at",
        "resolved_by",
        "resolved_at",
    )
    list_filter = ("status",)
    search_fields = (
        "container__container_number",
        "reason",
    )
    readonly_fields = ("imposed_at", "resolved_at")
