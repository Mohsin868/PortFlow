
from django.urls import path

from . import views

app_name = "warehouse"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("receive/", views.receipt_create, name="receipt_create"),
    path(
        "receipts/<int:pk>/store/",
        views.receipt_store,
        name="receipt_store",
    ),
]
