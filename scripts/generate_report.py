import argparse
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET


def get_repository_name():
    url = os.getenv("GIT_URL", "").strip()

    if url:
        name = urlsplit(url).path.rstrip("/").split("/")[-1]
        return name.removesuffix(".git")

    return os.getenv("JOB_NAME", "unknown-repository")


def read_test_results(xml_path):
    results = []
    root = ET.parse(xml_path).getroot()

    for case in root.findall(".//testcase"):
        name = case.get("name", "unknown")
        classname = case.get("classname", "")
        display_name = f"{classname}::{name}" if classname else name

        failure = case.find("failure")
        error = case.find("error")
        skipped = case.find("skipped")

        failure_node = failure if failure is not None else error

        if failure_node is not None:
            result = "failed"
            message = failure_node.get("message", "")
            details = (failure_node.text or "").strip()

            if details:
                message = f"{message}\n{details}".strip()

        elif skipped is not None:
            result = "skipped"
            message = skipped.get("message", "")

        else:
            result = "passed"
            message = None

        results.append({
            "name": display_name,
            "result": result,
            "failure_message": message
        })

    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--xml",
        default="artifacts/pytest-results.xml"
    )
    parser.add_argument(
        "--output",
        default="reports/test-report.json"
    )
    parser.add_argument(
        "--exit-code-file",
        default="artifacts/pytest-exit-code.txt"
    )
    args = parser.parse_args()

    xml_path = Path(args.xml)
    output_path = Path(args.output)
    exit_code_path = Path(args.exit_code_file)

    report_error = None

    try:
        tests = read_test_results(xml_path)
    except (OSError, ET.ParseError) as exc:
        tests = []
        report_error = str(exc)

    total = len(tests)
    passed = sum(t["result"] == "passed" for t in tests)
    failed = sum(t["result"] == "failed" for t in tests)
    skipped = sum(t["result"] == "skipped" for t in tests)

    # Read the actual pytest exit code recorded by Jenkins.
    try:
        if exit_code_path.is_file():
            test_exit_code = int(exit_code_path.read_text().strip())
        elif os.getenv("TEST_EXIT_CODE") is not None:
            test_exit_code = int(os.getenv("TEST_EXIT_CODE"))
        else:
            # Local fallback: infer status from actual XML results.
            test_exit_code = 1 if failed > 0 else 0
    except (OSError, ValueError) as exc:
        test_exit_code = 1
        report_error = str(exc)

    if failed > 0 or test_exit_code != 0:
        status = "failed" if total else "error"
    elif report_error or total == 0:
        status = "error"
    else:
        status = "passed"

    branch = (
        os.getenv("BRANCH_NAME")
        or os.getenv("GIT_BRANCH")
        or "unknown"
    ).removeprefix("origin/")

    report = {
        "repository_name": get_repository_name(),
        "branch": branch,
        "commit_sha": os.getenv("GIT_COMMIT", "unknown"),
        "pipeline_run_id": (
            os.getenv("BUILD_TAG")
            or os.getenv("BUILD_NUMBER")
            or "local-manual"
        ),
        "execution_timestamp": datetime.now(
            timezone.utc
        ).isoformat(),
        "tests": tests,
        "total_tests": total,
        "passed_tests": passed,
        "failed_tests": failed,
        "skipped_tests": skipped,
        "overall_status": status,
        "pytest_exit_code": test_exit_code,
        "report_error": report_error
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = output_path.with_suffix(".tmp")

    temporary_path.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    temporary_path.replace(output_path)

    print(json.dumps(report, indent=4))
    print(f"\nJSON report generated: {output_path}")


if __name__ == "__main__":
    main()
