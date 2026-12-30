
from django.urls import path

from . import views

app_name = "gate"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path(
        "pass/issue/<int:container_id>/",
        views.pass_issue,
        name="pass_issue",
    ),
    path(
        "release/<int:pass_id>/",
        views.container_release,
        name="container_release",
    ),
]
