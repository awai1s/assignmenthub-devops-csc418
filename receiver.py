
import json
import os

from pathlib import Path
from flask import Flask, request, jsonify


app = Flask(__name__)

# Location where the report will be saved
REPORT_PATH = Path(
    os.environ.get(
        "REPORT_PATH",
        "/reports/test-report.json"
    )
)


@app.get("/health")
def health():

    return jsonify({
        "status": "running",
        "receiver": "AssignmentHub Report Receiver"
    }), 200


@app.post("/report")
def receive_report():

    # Accept JSON only
    if not request.is_json:
        return jsonify({
            "error": "Content-Type must be application/json"
        }), 415

    report = request.get_json(silent=True)

    if not isinstance(report, dict):
        return jsonify({
            "error": "Invalid JSON report"
        }), 400

    # Check mandatory report fields
    required_fields = [
        "repository_name",
        "branch",
        "commit_sha",
        "pipeline_run_id",
        "execution_timestamp",
        "tests",
        "total_tests",
        "passed_tests",
        "failed_tests",
        "overall_status"
    ]

    missing = [
        field for field in required_fields
        if field not in report
    ]

    if missing:
        return jsonify({
            "error": "Missing report fields",
            "missing_fields": missing
        }), 400

    if not isinstance(report["tests"], list):
        return jsonify({
            "error": "Tests must be a list"
        }), 400

    try:

        # Ensure destination directory exists
        REPORT_PATH.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Write temporary file first
        temporary_path = REPORT_PATH.with_suffix(".tmp")

        temporary_path.write_text(
            json.dumps(report, indent=4, ensure_ascii=False),
            encoding="utf-8"
        )

        # Replace report atomically
        temporary_path.replace(REPORT_PATH)

        print(
            f"Report received and saved: {REPORT_PATH}",
            flush=True
        )

        return jsonify({
            "message": "Test report saved successfully",
            "filename": REPORT_PATH.name
        }), 201

    except OSError as exc:

        app.logger.exception("Could not save report")

        return jsonify({
            "error": "Could not save report",
            "details": str(exc)
        }), 500


if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5001,
        debug=False
    )
