
import json

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from qa.console.backend.qa_console import views


@pytest.fixture
def staff_user(db):
    User = get_user_model()

    return User.objects.create_user(
        username="qa_admin",
        password="TestPassword123!",
        is_staff=True,
        is_superuser=True,
    )


@pytest.fixture
def staff_client(client, staff_user):
    client.force_login(staff_user)
    return client


@pytest.fixture
def non_staff_client(client, db):
    User = get_user_model()

    user = User.objects.create_user(
        username="regular_user",
        password="TestPassword123!",
        is_staff=False,
    )

    client.force_login(user)
    return client


@pytest.mark.django_db
def test_reports_endpoint_returns_available_reports(staff_client, monkeypatch, tmp_path):
    (tmp_path / "latest.json").write_text("{}", encoding="utf-8")
    (tmp_path / "latest-junit.xml").write_text("<testsuites />", encoding="utf-8")
    (tmp_path / "coverage.json").write_text("{}", encoding="utf-8")

    htmlcov = tmp_path / "htmlcov"
    htmlcov.mkdir()
    (htmlcov / "index.html").write_text("<html></html>", encoding="utf-8")

    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)
    monkeypatch.setattr(views.settings, "BASE_DIR", tmp_path)

    response = staff_client.get(reverse("qa_console:available_reports"))

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert data["total"] == 4
    assert all(report["available"] for report in data["reports"])


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("report_name", "filename"),
    [
        ("execution", "latest.json"),
        ("junit", "latest-junit.xml"),
        ("coverage", "coverage.json"),
        ("htmlcov", "index.html"),
    ],
)
def test_report_downloads_work(
    staff_client,
    monkeypatch,
    tmp_path,
    report_name,
    filename,
):
    reports_dir = tmp_path / "reports"
    reports_dir.mkdir()

    if report_name == "htmlcov":
        htmlcov_dir = tmp_path / "htmlcov"
        htmlcov_dir.mkdir()
        file_path = htmlcov_dir / filename
    else:
        file_path = reports_dir / filename

    file_path.write_text("test report content", encoding="utf-8")

    monkeypatch.setattr(views, "REPORTS_DIR", reports_dir)
    monkeypatch.setattr(views.settings, "BASE_DIR", tmp_path)

    response = staff_client.get(
        reverse(
            "qa_console:download_report",
            kwargs={"report_name": report_name},
        )
    )

    assert response.status_code == 200
    assert response["Content-Disposition"].startswith("attachment")


@pytest.mark.django_db
def test_unknown_report_download_returns_404(staff_client):
    response = staff_client.get(
        reverse(
            "qa_console:download_report",
            kwargs={"report_name": "unknown"},
        )
    )

    assert response.status_code == 404


@pytest.mark.django_db
def test_reports_endpoint_requires_staff_access(non_staff_client):
    response = non_staff_client.get(reverse("qa_console:available_reports"))

    assert response.status_code == 302


@pytest.mark.django_db
def test_execution_history_returns_records(staff_client, monkeypatch, tmp_path):
    history = {
        "project": "PortFlow",
        "status": "passed",
        "started_at": "2026-12-20T18:00:00",
        "finished_at": "2026-12-20T18:00:05",
        "duration_seconds": 5,
        "exit_code": 0,
        "test_summary": {
            "total": 5,
            "passed": 5,
            "failed": 0,
            "errors": 0,
            "skipped": 0,
        },
        "output": "TOTAL 66 14 79%",
    }

    (tmp_path / "run_test.json").write_text(
        json.dumps(history),
        encoding="utf-8",
    )

    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)

    response = staff_client.get(reverse("qa_console:execution_history"))

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert data["total"] == 1
    assert data["history"][0]["test_summary"]["passed"] == 5


@pytest.mark.django_db
def test_execution_history_requires_staff_access(non_staff_client):
    response = non_staff_client.get(reverse("qa_console:execution_history"))

    assert response.status_code == 302
