
from django.contrib import admin

from .models import (
    CustomsDeclaration,
    CustomsDuty,
    CustomsHold,
    CustomsInspection,
)


@admin.register(CustomsDeclaration)
class CustomsDeclarationAdmin(admin.ModelAdmin):
    list_display = (
        "declaration_number",
        "container",
        "status",
        "declared_value",
        "currency",
        "created_by",
        "created_at",
    )

    list_filter = ("status", "currency", "customs_office")
    search_fields = (
        "declaration_number",
        "container__container_number",
        "goods_description",
    )
    readonly_fields = ("created_at", "updated_at", "submitted_at")


@admin.register(CustomsDuty)
class CustomsDutyAdmin(admin.ModelAdmin):
    list_display = (
        "declaration",
        "duty_type",
        "taxable_amount",
        "rate_percent",
        "amount",
        "currency",
        "assessed_by",
        "assessed_at",
    )

    list_filter = ("duty_type", "currency")
    search_fields = ("declaration__declaration_number",)


@admin.register(CustomsInspection)
class CustomsInspectionAdmin(admin.ModelAdmin):
    list_display = (
        "declaration",
        "inspection_type",
        "outcome",
        "inspector",
        "inspected_at",
    )

    list_filter = ("inspection_type", "outcome")
    search_fields = (
        "declaration__declaration_number",
        "findings",
    )


@admin.register(CustomsHold)
class CustomsHoldAdmin(admin.ModelAdmin):
    list_display = (
        "declaration",
        "status",
        "imposed_by",
        "imposed_at",
        "resolved_by",
        "resolved_at",
    )

    list_filter = ("status",)
    search_fields = (
        "declaration__declaration_number",
        "reason",
    )
