import argparse
import json
import sys
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--report",
        default="reports/test-report.json"
    )
    parser.add_argument(
        "--url",
        default="http://host.docker.internal:5001/report"
    )
    args = parser.parse_args()

    report_path = Path(args.report)

    if not report_path.is_file():
        print(f"ERROR: Report not found: {report_path}")
        return 1

    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))

        request = Request(
            args.url,
            data=json.dumps(report).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST"
        )

        with urlopen(request, timeout=20) as response:
            body = response.read().decode("utf-8")
            print(f"HTTP Status: {response.status}")
            print(f"Receiver Response: {body}")

            if response.status != 201:
                return 1

        print("Report delivered successfully.")
        return 0

    except (OSError, json.JSONDecodeError, URLError, HTTPError) as exc:
        print(f"ERROR: Report delivery failed: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
