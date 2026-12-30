
from django.urls import path

from . import views


app_name = "security"

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("inspections/create/", views.inspection_create, name="inspection_create"),
    path("holds/create/", views.hold_create, name="hold_create"),
    path("holds/<int:pk>/release/", views.hold_release, name="hold_release"),
]
