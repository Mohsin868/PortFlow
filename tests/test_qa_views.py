
import json
import subprocess

import pytest
from django.contrib.auth import get_user_model
from django.urls import reverse

from qa.console.backend.qa_console import views


@pytest.fixture
def staff_client(client, db):
    User = get_user_model()
    user = User.objects.create_user(
        username="qa_views_admin",
        password="TestPassword123!",
        is_staff=True,
        is_superuser=True,
    )
    client.force_login(user)
    return client


# --------------------------------------------------
# HELPER FUNCTION TESTS
# --------------------------------------------------

def test_get_latest_result_missing_file(monkeypatch, tmp_path):
    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)

    assert views.get_latest_result() is None


def test_get_latest_result_valid_file(monkeypatch, tmp_path):
    data = {"status": "passed", "exit_code": 0}
    (tmp_path / "latest.json").write_text(
        json.dumps(data), encoding="utf-8"
    )
    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)

    assert views.get_latest_result() == data


def test_get_latest_result_invalid_json(monkeypatch, tmp_path):
    (tmp_path / "latest.json").write_text(
        "{invalid json", encoding="utf-8"
    )
    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)

    assert views.get_latest_result() is None


def test_get_test_statistics_missing_file(monkeypatch, tmp_path):
    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)

    result = views.get_test_statistics()

    assert result == {
        "total": 0,
        "passed": 0,
        "failed": 0,
        "errors": 0,
        "skipped": 0,
    }


def test_get_test_statistics_valid_xml(monkeypatch, tmp_path):
    xml = """
    <testsuites>
        <testsuite tests="5" failures="1" errors="1" skipped="1"/>
    </testsuites>
    """
    (tmp_path / "latest-junit.xml").write_text(xml, encoding="utf-8")
    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)

    result = views.get_test_statistics()

    assert result == {
        "total": 5,
        "passed": 2,
        "failed": 1,
        "errors": 1,
        "skipped": 1,
    }


def test_get_test_statistics_single_suite(monkeypatch, tmp_path):
    xml = '<testsuite tests="3" failures="0" errors="0" skipped="0"/>'
    (tmp_path / "latest-junit.xml").write_text(xml, encoding="utf-8")
    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)

    result = views.get_test_statistics()

    assert result["total"] == 3
    assert result["passed"] == 3


def test_get_test_statistics_invalid_xml(monkeypatch, tmp_path):
    (tmp_path / "latest-junit.xml").write_text(
        "<testsuites>", encoding="utf-8"
    )
    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)

    assert views.get_test_statistics()["total"] == 0


def test_get_coverage_valid_output():
    assert views.get_coverage("TOTAL 100 20 80%") == 80


def test_get_coverage_missing_output():
    assert views.get_coverage("") is None


# --------------------------------------------------
# OVERVIEW ENDPOINT TESTS
# --------------------------------------------------

def test_overview_without_execution_data(
    staff_client, monkeypatch, tmp_path
):
    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)

    response = staff_client.get(reverse("qa_console:overview"))

    assert response.status_code == 200
    assert response.json()["status"] == "no_data"
    assert response.json()["coverage"] is None


def test_overview_with_execution_data(
    staff_client, monkeypatch, tmp_path
):
    result = {
        "status": "passed",
        "output": "TOTAL 100 20 80%",
        "duration_seconds": 5,
        "finished_at": "2026-12-20T20:00:00",
        "exit_code": 0,
    }
    (tmp_path / "latest.json").write_text(
        json.dumps(result), encoding="utf-8"
    )
    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)

    response = staff_client.get(reverse("qa_console:overview"))

    assert response.status_code == 200
    assert response.json()["status"] == "passed"
    assert response.json()["coverage"] == 80
    assert response.json()["exit_code"] == 0


# --------------------------------------------------
# TEST RUNNER ENDPOINT TESTS
# --------------------------------------------------

def test_run_tests_success(
    staff_client, monkeypatch
):
    process = subprocess.CompletedProcess(
        args=[], returncode=0, stdout="Tests passed", stderr=""
    )
    result = {
        "status": "passed",
        "output": "TOTAL 100 20 80%",
        "duration_seconds": 5,
        "finished_at": "2026-12-20T20:00:00",
    }

    monkeypatch.setattr(views.subprocess, "run", lambda *a, **k: process)
    monkeypatch.setattr(views, "get_latest_result", lambda: result)
    monkeypatch.setattr(views, "get_test_statistics", lambda: {
        "total": 5, "passed": 5, "failed": 0, "errors": 0, "skipped": 0
    })

    response = staff_client.post(reverse("qa_console:run_tests"))

    assert response.status_code == 200
    assert response.json()["status"] == "passed"
    assert response.json()["coverage"] == 80


def test_run_tests_nonzero_exit_code(
    staff_client, monkeypatch
):
    process = subprocess.CompletedProcess(
        args=[], returncode=1, stdout="", stderr="Test failure"
    )
    result = {"status": "failed", "output": ""}

    monkeypatch.setattr(views.subprocess, "run", lambda *a, **k: process)
    monkeypatch.setattr(views, "get_latest_result", lambda: result)
    monkeypatch.setattr(views, "get_test_statistics", lambda: {})

    response = staff_client.post(reverse("qa_console:run_tests"))

    assert response.status_code == 200
    assert response.json()["message"] == "QA execution completed with errors."


def test_run_tests_without_generated_report(
    staff_client, monkeypatch
):
    process = subprocess.CompletedProcess(
        args=[], returncode=0, stdout="Output", stderr=""
    )

    monkeypatch.setattr(views.subprocess, "run", lambda *a, **k: process)
    monkeypatch.setattr(views, "get_latest_result", lambda: None)

    response = staff_client.post(reverse("qa_console:run_tests"))

    assert response.status_code == 500
    assert response.json()["status"] == "error"


def test_run_tests_timeout(staff_client, monkeypatch):
    def raise_timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="qa.runner", timeout=620)

    monkeypatch.setattr(views.subprocess, "run", raise_timeout)

    response = staff_client.post(reverse("qa_console:run_tests"))

    assert response.status_code == 504
    assert response.json()["status"] == "timeout"


def test_run_tests_os_error(staff_client, monkeypatch):
    def raise_os_error(*args, **kwargs):
        raise OSError("Runner could not start")

    monkeypatch.setattr(views.subprocess, "run", raise_os_error)

    response = staff_client.post(reverse("qa_console:run_tests"))

    assert response.status_code == 500
    assert "Runner could not start" in response.json()["message"]


def test_run_tests_already_running(staff_client, monkeypatch):
    class BusyLock:
        def acquire(self, blocking=False):
            return False

        def release(self):
            raise AssertionError("Busy lock must not be released here")

    monkeypatch.setattr(views, "RUN_LOCK", BusyLock())

    response = staff_client.post(reverse("qa_console:run_tests"))

    assert response.status_code == 409
    assert response.json()["status"] == "running"


# --------------------------------------------------
# TEST RESULTS ENDPOINT TESTS
# --------------------------------------------------

def test_test_results_missing_file(
    staff_client, monkeypatch, tmp_path
):
    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)

    response = staff_client.get(reverse("qa_console:test_results"))

    assert response.status_code == 200
    assert response.json()["status"] == "no_data"
    assert response.json()["total"] == 0


def test_test_results_all_statuses(
    staff_client, monkeypatch, tmp_path
):
    xml = """
    <testsuites>
        <testsuite tests="4">
            <testcase name="passed_test" classname="tests.sample" time="0.1"/>
            <testcase name="failed_test" classname="tests.sample" time="0.2">
                <failure message="Assertion failed">Failure details</failure>
            </testcase>
            <testcase name="error_test" classname="tests.sample" time="0.3">
                <error message="Runtime error">Error details</error>
            </testcase>
            <testcase name="skipped_test" classname="tests.sample" time="0.4">
                <skipped message="Not applicable"/>
            </testcase>
        </testsuite>
    </testsuites>
    """
    (tmp_path / "latest-junit.xml").write_text(xml, encoding="utf-8")
    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)

    response = staff_client.get(reverse("qa_console:test_results"))

    assert response.status_code == 200
    data = response.json()

    assert data["total"] == 4
    assert data["statistics"]["passed"] == 1
    assert data["statistics"]["failed"] == 1
    assert data["statistics"]["errors"] == 1
    assert data["statistics"]["skipped"] == 1


def test_test_results_invalid_xml(
    staff_client, monkeypatch, tmp_path
):
    (tmp_path / "latest-junit.xml").write_text(
        "<testsuites>", encoding="utf-8"
    )
    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)

    response = staff_client.get(reverse("qa_console:test_results"))

    assert response.status_code == 500
    assert response.json()["status"] == "error"


# --------------------------------------------------
# COVERAGE ENDPOINT TESTS
# --------------------------------------------------

def test_coverage_report_missing_file(
    staff_client, monkeypatch, tmp_path
):
    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)

    response = staff_client.get(reverse("qa_console:coverage_report"))

    assert response.status_code == 404


def test_coverage_report_success(
    staff_client, monkeypatch, tmp_path
):
    data = {
        "totals": {
            "num_statements": 100,
            "covered_lines": 80,
            "missing_lines": 20,
            "percent_covered": 80,
        },
        "files": {
            "file_a.py": {
                "summary": {
                    "num_statements": 10,
                    "covered_lines": 5,
                    "missing_lines": 5,
                    "percent_covered": 50,
                },
                "missing_lines": [2, 4, 6],
            },
            "file_b.py": {
                "summary": {
                    "num_statements": 10,
                    "covered_lines": 9,
                    "missing_lines": 1,
                    "percent_covered": 90,
                },
                "missing_lines": [8],
            },
        },
    }
    (tmp_path / "coverage.json").write_text(
        json.dumps(data), encoding="utf-8"
    )
    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)

    response = staff_client.get(reverse("qa_console:coverage_report"))

    assert response.status_code == 200
    result = response.json()
    assert result["summary"]["percent_covered"] == 80
    assert result["total_files"] == 2
    assert result["files"][0]["path"] == "file_a.py"


def test_coverage_report_invalid_json(
    staff_client, monkeypatch, tmp_path
):
    (tmp_path / "coverage.json").write_text(
        "{invalid", encoding="utf-8"
    )
    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)

    response = staff_client.get(reverse("qa_console:coverage_report"))

    assert response.status_code == 500


def test_coverage_report_invalid_structure(
    staff_client, monkeypatch, tmp_path
):
    (tmp_path / "coverage.json").write_text(
        json.dumps({"files": None}), encoding="utf-8"
    )
    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)

    response = staff_client.get(reverse("qa_console:coverage_report"))

    assert response.status_code == 500


# --------------------------------------------------
# EXECUTION HISTORY EDGE CASES
# --------------------------------------------------

def test_execution_history_skips_corrupted_records(
    staff_client, monkeypatch, tmp_path
):
    (tmp_path / "run_invalid.json").write_text(
        "{invalid json", encoding="utf-8"
    )
    (tmp_path / "run_valid.json").write_text(
        json.dumps({"status": "passed"}), encoding="utf-8"
    )
    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)

    response = staff_client.get(reverse("qa_console:execution_history"))

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["history"][0]["status"] == "passed"


def test_execution_history_default_values(
    staff_client, monkeypatch, tmp_path
):
    (tmp_path / "run_old.json").write_text(
        json.dumps({}), encoding="utf-8"
    )
    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)

    response = staff_client.get(reverse("qa_console:execution_history"))

    record = response.json()["history"][0]
    assert record["project"] == "PortFlow"
    assert record["status"] == "unknown"
    assert record["test_summary"]["total"] == 0
    assert record["coverage"] is None


# --------------------------------------------------
# REPORT AVAILABILITY AND DOWNLOAD EDGE CASES
# --------------------------------------------------

def test_available_reports_when_files_are_missing(
    staff_client, monkeypatch, tmp_path
):
    monkeypatch.setattr(views, "REPORTS_DIR", tmp_path)
    monkeypatch.setattr(views.settings, "BASE_DIR", tmp_path)

    response = staff_client.get(reverse("qa_console:available_reports"))

    assert response.status_code == 200

    data = response.json()
    assert data["total"] == 1
    assert data["reports"][0]["title"] == "HTML Coverage Report"
    assert data["reports"][0]["available"] is False


@pytest.mark.parametrize(
    "report_name",
    ["execution", "junit", "coverage", "htmlcov"],
)

def test_download_report_when_file_is_missing(
    staff_client, monkeypatch, tmp_path, report_name
):
    reports_dir = tmp_path / "reports"
    reports_dir.mkdir()

    monkeypatch.setattr(views, "REPORTS_DIR", reports_dir)
    monkeypatch.setattr(views.settings, "BASE_DIR", tmp_path)

    response = staff_client.get(
        reverse(
            "qa_console:download_report",
            kwargs={"report_name": report_name},
        )
    )

    assert response.status_code == 404
    assert response.json()["status"] == "error"
