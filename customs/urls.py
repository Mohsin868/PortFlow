
from django.urls import path

from . import views


app_name = "customs"

urlpatterns = [
    path(
        "",
        views.declaration_list,
        name="declaration_list",
    ),
    path(
        "declarations/create/",
        views.declaration_create,
        name="declaration_create",
    ),
    path(
        "declarations/<int:pk>/",
        views.declaration_detail,
        name="declaration_detail",
    ),
    path(
        "declarations/<int:pk>/submit/",
        views.declaration_submit,
        name="declaration_submit",
    ),
    path(
        "declarations/<int:pk>/start-review/",
        views.declaration_start_review,
        name="declaration_start_review",
    ),
    path(
        "declarations/<int:pk>/inspections/create/",
        views.inspection_create,
        name="inspection_create",
    ),
    path(
        "declarations/<int:pk>/duties/create/",
        views.duty_create,
        name="duty_create",
    ),
    path(
        "declarations/<int:pk>/approve/",
        views.declaration_approve,
        name="declaration_approve",
    ),
    path(
        "declarations/<int:pk>/holds/create/",
        views.hold_create,
        name="hold_create",
    ),
    path(
        "declarations/<int:pk>/holds/<int:hold_id>/release/",
        views.hold_release,
        name="hold_release",
    ),
]
