
from django.urls import path

from . import views


app_name = "yard"


urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("assign/", views.assign_container, name="assign_container"),
]
