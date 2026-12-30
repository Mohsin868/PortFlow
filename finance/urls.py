
from django.urls import path

from . import views

app_name = "finance"

urlpatterns = [
    path(
        "",
        views.invoice_list,
        name="invoice_list",
    ),
    path(
        "invoices/create/<int:declaration_id>/",
        views.invoice_create,
        name="invoice_create",
    ),
    path(
        "invoices/<int:pk>/",
        views.invoice_detail,
        name="invoice_detail",
    ),
    path(
        "payments/",
        views.payment_list,
        name="payment_list",
    ),
    path(
        "invoices/<int:invoice_id>/payments/create/",
        views.payment_create,
        name="payment_create",
    ),
    path(
        "payments/<int:pk>/verify/",
        views.payment_verify,
        name="payment_verify",
    ),
]
