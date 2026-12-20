import json
import re
import xml.etree.ElementTree as ET

import subprocess
import sys
import threading

from pathlib import Path

from django.conf import settings
from django.contrib.admin.views.decorators import staff_member_required

from django.views.decorators.http import require_GET, require_POST

from django.http import FileResponse, JsonResponse


REPORTS_DIR = Path(settings.BASE_DIR) / "qa" / "reports"
RUN_LOCK = threading.Lock()


def get_latest_result():
    result_file = REPORTS_DIR / "latest.json"

    if not result_file.exists():
        return None

    try:
        return json.loads(result_file.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def get_test_statistics():
    junit_file = REPORTS_DIR / "latest-junit.xml"

    statistics = {
        "total": 0,
        "passed": 0,
        "failed": 0,
        "errors": 0,
        "skipped": 0,
    }

    if not junit_file.exists():
        return statistics

    try:
        root = ET.parse(junit_file).getroot()

        suites = (
            [root]
            if root.tag == "testsuite"
            else root.findall(".//testsuite")
        )

        for suite in suites:
            statistics["total"] += int(suite.get("tests", 0))
            statistics["failed"] += int(suite.get("failures", 0))
            statistics["errors"] += int(suite.get("errors", 0))
            statistics["skipped"] += int(suite.get("skipped", 0))

        statistics["passed"] = (
            statistics["total"]
            - statistics["failed"]
            - statistics["errors"]
            - statistics["skipped"]
        )

    except (ET.ParseError, OSError, ValueError):
        pass

    return statistics


def get_coverage(output):
    match = re.search(
        r"TOTAL\s+\d+\s+\d+\s+(\d+)%",
        output or "",
    )

    return int(match.group(1)) if match else None


@require_GET
@staff_member_required
def overview(request):
    result = get_latest_result()

    if result is None:
        return JsonResponse({
            "project": "PortFlow",
            "status": "no_data",
            "message": "No QA execution report is available yet.",
            "statistics": get_test_statistics(),
            "coverage": None,
            "duration_seconds": None,
            "last_execution": None,
        })

    output = result.get("output", "")

    return JsonResponse({
        "project": "PortFlow",
        "status": result.get("status", "unknown"),
        "statistics": get_test_statistics(),
        "coverage": get_coverage(output),
        "duration_seconds": result.get("duration_seconds"),
        "last_execution": result.get("finished_at"),
        "exit_code": result.get("exit_code"),
    })




@require_POST
@staff_member_required
def run_tests(request):
    if not RUN_LOCK.acquire(blocking=False):
        return JsonResponse(
            {
                "status": "running",
                "message": "A QA execution is already in progress.",
            },
            status=409,
        )

    try:
        process = subprocess.run(
            [sys.executable, "-m", "qa.runner"],
            cwd=settings.BASE_DIR,
            capture_output=True,
            text=True,
            timeout=620,
            shell=False,
        )

        result = get_latest_result()

        if result is None:
            return JsonResponse(
                {
                    "status": "error",
                    "message": "The QA runner did not produce a report.",
                    "output": process.stdout,
                    "errors": process.stderr,
                },
                status=500,
            )

        return JsonResponse(
            {
                "status": result.get("status", "unknown"),
                "message": (
                    "QA execution completed."
                    if process.returncode == 0
                    else "QA execution completed with errors."
                ),
                "statistics": get_test_statistics(),
                "coverage": get_coverage(result.get("output", "")),
                "duration_seconds": result.get("duration_seconds"),
                "last_execution": result.get("finished_at"),
                "exit_code": process.returncode,
                "output": result.get("output", ""),
            }
        )

    except subprocess.TimeoutExpired:
        return JsonResponse(
            {
                "status": "timeout",
                "message": "QA execution exceeded the 620-second limit.",
            },
            status=504,
        )

    except OSError as exc:
        return JsonResponse(
            {
                "status": "error",
                "message": str(exc),
            },
            status=500,
        )

    finally:
        RUN_LOCK.release()



@require_GET
@staff_member_required
def test_results(request):
    junit_file = REPORTS_DIR / "latest-junit.xml"

    if not junit_file.exists():
        return JsonResponse({
            "status": "no_data",
            "message": "No test execution report is available yet.",
            "total": 0,
            "results": [],
        })

    try:
        root = ET.parse(junit_file).getroot()

        results = []

        for testcase in root.iter("testcase"):
            failure = testcase.find("failure")
            error = testcase.find("error")
            skipped = testcase.find("skipped")

            if failure is not None:
                status = "failed"
                detail = failure
            elif error is not None:
                status = "error"
                detail = error
            elif skipped is not None:
                status = "skipped"
                detail = skipped
            else:
                status = "passed"
                detail = None

            results.append({
                "name": testcase.get("name", "Unnamed test"),
                "classname": testcase.get("classname", ""),
                "duration_seconds": float(testcase.get("time", 0)),
                "status": status,
                "message": (
                    detail.get("message", "")
                    if detail is not None else ""
                ),
                "details": (
                    (detail.text or "").strip()
                    if detail is not None else ""
                ),
            })

        counts = {
            "total": len(results),
            "passed": sum(r["status"] == "passed" for r in results),
            "failed": sum(r["status"] == "failed" for r in results),
            "errors": sum(r["status"] == "error" for r in results),
            "skipped": sum(r["status"] == "skipped" for r in results),
        }

        return JsonResponse({
            "status": "success",
            "statistics": counts,
            "total": len(results),
            "results": results,
        })

    except (ET.ParseError, OSError, ValueError) as exc:
        return JsonResponse({
            "status": "error",
            "message": f"Unable to read the test report: {exc}",
            "total": 0,
            "results": [],
        }, status=500)



@staff_member_required
@require_GET
def coverage_report(request):
    """Return the latest coverage report with per-file details."""

    coverage_file = REPORTS_DIR / "coverage.json"

    if not coverage_file.exists():
        return JsonResponse(
            {
                "status": "error",
                "message": "Coverage report not found. Run the QA test suite first.",
            },
            status=404,
        )

    try:
        with coverage_file.open("r", encoding="utf-8") as file:
            data = json.load(file)

        totals = data.get("totals", {})
        raw_files = data.get("files", {})

        files = []

        for file_path, details in raw_files.items():
            summary = details.get("summary", {})

            files.append({
                "path": file_path,
                "statements": summary.get("num_statements", 0),
                "missing": summary.get("missing_lines", 0),
                "covered": summary.get("covered_lines", 0),
                "percent_covered": summary.get("percent_covered", 0),
                "missing_lines": details.get("missing_lines", []),
            })

        files.sort(key=lambda item: item["percent_covered"])

        return JsonResponse({
            "status": "success",
            "summary": {
                "statements": totals.get("num_statements", 0),
                "covered": totals.get("covered_lines", 0),
                "missing": totals.get("missing_lines", 0),
                "percent_covered": totals.get("percent_covered", 0),
            },
            "total_files": len(files),
            "files": files,
        })

    except (json.JSONDecodeError, OSError, TypeError, AttributeError) as error:
        return JsonResponse(
            {
                "status": "error",
                "message": f"Unable to read coverage report: {error}",
            },
            status=500,
        )

@require_GET
@staff_member_required
def execution_history(request):
    """Return the latest 100 QA execution history records."""

    history_files = sorted(
        REPORTS_DIR.glob("run_*.json"),
        key=lambda file: file.stat().st_mtime,
        reverse=True,
    )[:100]

    history = []

    for history_file in history_files:
        try:
            result = json.loads(
                history_file.read_text(encoding="utf-8")
            )

            history.append({
                "id": history_file.stem,
                "project": result.get("project", "PortFlow"),
                "status": result.get("status", "unknown"),
                "started_at": result.get("started_at"),
                "finished_at": result.get("finished_at"),
                "duration_seconds": result.get("duration_seconds"),
                "exit_code": result.get("exit_code"),
                "test_summary": result.get("test_summary", {
                    "total": 0,
                    "passed": 0,
                    "failed": 0,
                    "errors": 0,
                    "skipped": 0,
                }),
                "coverage": get_coverage(result.get("output", "")),
            })

        except (json.JSONDecodeError, OSError, TypeError):
            continue

    return JsonResponse({
        "status": "success",
        "total": len(history),
        "history": history,
    })


@require_GET
@staff_member_required
def available_reports(request):
    """Return metadata for available QA report files."""

    report_files = {
        "Execution Report": "latest.json",
        "JUnit Test Report": "latest-junit.xml",
        "Coverage Data": "coverage.json",
    }

    reports = []

    for title, filename in report_files.items():
        file_path = REPORTS_DIR / filename

        if not file_path.is_file():
            continue

        stat = file_path.stat()

        reports.append({
            "title": title,
            "filename": filename,
            "size_bytes": stat.st_size,
            "last_modified": stat.st_mtime,
            "available": True,
        })

    htmlcov_path = settings.BASE_DIR / "htmlcov" / "index.html"

    reports.append({
        "title": "HTML Coverage Report",
        "filename": "htmlcov/index.html",
        "size_bytes": htmlcov_path.stat().st_size if htmlcov_path.is_file() else 0,
        "last_modified": htmlcov_path.stat().st_mtime if htmlcov_path.is_file() else None,
        "available": htmlcov_path.is_file(),
    })

    return JsonResponse({
        "status": "success",
        "total": len(reports),
        "reports": reports,
    })

@require_GET
@staff_member_required
def download_report(request, report_name):
    """Allow staff users to download approved QA reports."""

    allowed_reports = {
        "execution": ("latest.json", "application/json"),
        "junit": ("latest-junit.xml", "application/xml"),
        "coverage": ("coverage.json", "application/json"),
        "htmlcov": ("htmlcov/index.html", "text/html"),
    }

    report = allowed_reports.get(report_name)

    if report is None:
        return JsonResponse(
            {"status": "error", "message": "Report not found."},
            status=404,
        )

    filename, content_type = report

    if report_name == "htmlcov":
        file_path = settings.BASE_DIR / filename
    else:
        file_path = REPORTS_DIR / filename

    if not file_path.is_file():
        return JsonResponse(
            {"status": "error", "message": "Report file is unavailable."},
            status=404,
        )

    return FileResponse(
        file_path.open("rb"),
        as_attachment=True,
        filename=Path(filename).name,
        content_type=content_type,
    )