
from django.contrib import admin

from .models import Invoice, Payment, PaymentVerification


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = (
        "invoice_number",
        "declaration",
        "total_amount",
        "currency",
        "status",
        "issued_at",
    )

    list_filter = ("status", "currency", "created_at")

    search_fields = (
        "invoice_number",
        "declaration__declaration_number",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
        "issued_at",
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        "reference_number",
        "invoice",
        "amount",
        "payment_method",
        "status",
        "payment_date",
        "recorded_by",
    )

    list_filter = (
        "status",
        "payment_method",
        "payment_date",
    )

    search_fields = (
        "reference_number",
        "invoice__invoice_number",
    )

    readonly_fields = (
        "created_at",
        "updated_at",
    )


@admin.register(PaymentVerification)
class PaymentVerificationAdmin(admin.ModelAdmin):
    list_display = (
        "payment",
        "decision",
        "reviewed_by",
        "reviewed_at",
    )

    list_filter = ("decision", "reviewed_at")

    search_fields = (
        "payment__reference_number",
        "reviewed_by__username",
    )

    readonly_fields = ("reviewed_at",)
