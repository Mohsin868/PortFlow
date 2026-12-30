
from django.urls import path

from . import views


app_name = "freight"


urlpatterns = [
    path("", views.manifest_list, name="manifest_list"),
    path("create/", views.manifest_create, name="manifest_create"),
    path("<int:pk>/", views.manifest_detail, name="manifest_detail"),
    path("<int:pk>/wagons/add/", views.wagon_create, name="wagon_create"),
    path("<int:pk>/containers/add/", views.container_create, name="container_create"),
    path("<int:pk>/submit/", views.manifest_submit, name="manifest_submit"),
    path("<int:pk>/arrival/", views.manifest_arrival, name="manifest_arrival"),
    path("<int:pk>/processing/", views.manifest_start_processing, name="manifest_start_processing"),
]
