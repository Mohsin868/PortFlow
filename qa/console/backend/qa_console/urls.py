from django.urls import path
from . import views

app_name = "qa_console"

urlpatterns = [
    path("overview/", views.overview, name="overview"),
    path("run/", views.run_tests, name="run_tests"),
    path("results/", views.test_results, name="test_results"),
    path("coverage/", views.coverage_report, name="coverage_report"),
    path("history/", views.execution_history, name="execution_history"),
    path("reports/", views.available_reports, name="available_reports"),
    path("reports/download/<str:report_name>/", views.download_report, name="download_report"),
]