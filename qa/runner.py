
import json
import subprocess
import sys
import time

import xml.etree.ElementTree as ET


from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORTS_DIR = PROJECT_ROOT / "qa" / "reports"

TEST_COMMAND = [
    sys.executable,
    "-m",
    "pytest",
    "-v",
    "--junitxml=qa/reports/latest-junit.xml",
]


def save_result(result):
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_%f")

    history_file = REPORTS_DIR / f"run_{timestamp}.json"
    latest_file = REPORTS_DIR / "latest.json"

    content = json.dumps(result, indent=4)

    history_file.write_text(content, encoding="utf-8")
    latest_file.write_text(content, encoding="utf-8")

    return latest_file, history_file

def parse_junit_report():
    report_path = REPORTS_DIR / "latest-junit.xml"

    statistics = {
        "total": 0,
        "passed": 0,
        "failed": 0,
        "errors": 0,
        "skipped": 0,
    }

    if not report_path.exists():
        return statistics

    try:
        root = ET.parse(report_path).getroot()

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
        return statistics

    return statistics

def run_tests():
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    junit_path = REPORTS_DIR / "latest-junit.xml"

    if junit_path.exists():
        junit_path.unlink()
    started_at = datetime.now(timezone.utc)
    start_time = time.perf_counter()

    print("\n========== PORTFLOW QA RUNNER ==========")
    print("Starting automated test execution...\n")

    try:
        process = subprocess.run(
            TEST_COMMAND,
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=600,
            shell=False,
            check=False,
        )

        output = process.stdout + process.stderr
        exit_code = process.returncode

    except subprocess.TimeoutExpired as error:
        output = str(error.stdout or "") + "\nTest execution timed out."
        exit_code = -1

    duration = round(time.perf_counter() - start_time, 3)

    test_summary = parse_junit_report()

    result = {
        "project": "PortFlow",
        "status": "passed" if exit_code == 0 else "failed",
        "started_at": started_at.isoformat(),
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "duration_seconds": duration,
        "exit_code": exit_code,
        "command": TEST_COMMAND,
        "output": output,
        "junit_report": "qa/reports/latest-junit.xml",
        "test_summary": test_summary,
    }

    latest_file, history_file = save_result(result)

    print(output)

    print("\n========== QA EXECUTION SUMMARY ==========")
    print("Status:", result["status"].upper())
    print("Duration:", duration, "seconds")
    print("Exit code:", exit_code)
    print("Latest result:", latest_file)
    print("History result:", history_file)
    print("==========================================\n")

    return exit_code


if __name__ == "__main__":
    raise SystemExit(run_tests())
