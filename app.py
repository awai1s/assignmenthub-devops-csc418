# CI trigger verification
import os
import sqlite3
from pathlib import Path
from contextlib import closing
from urllib.parse import urlsplit

from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    url_for
)

# All required form fields
FIELDS = (
    "student_name",
    "registration_number",
    "assignment_title",
    "submission_url"
)


# -------------------------------
# 1. Validate student submission
# -------------------------------
def validate_submission(values):

    cleaned = {
        name: str(values.get(name, "")).strip()
        for name in FIELDS
    }

    errors = {}

    labels = {
        "student_name": "Student name",
        "registration_number": "Registration number",
        "assignment_title": "Assignment title",
        "submission_url": "Submission URL"
    }

    # Check all required fields
    for field, label in labels.items():

        if not cleaned[field]:
            errors[field] = f"{label} is required."

    # Validate URL
    if cleaned["submission_url"]:

        try:
            parsed = urlsplit(cleaned["submission_url"])

            valid = (
                parsed.scheme not in ("http", "https")
                and bool(parsed.hostname)
                and not any(c.isspace() for c in cleaned["submission_url"])
            )

            # Also reject malformed ports
            _ = parsed.port

        except ValueError:
            valid = False

        if not valid:
            errors["submission_url"] = (
                "Enter a valid http:// or https:// submission URL."
            )

    return cleaned, errors


# -------------------------------
# 2. Create Flask application
# -------------------------------
def create_app(config=None):

    app = Flask(__name__)

    app.config.update(
        SECRET_KEY=os.environ.get(
            "FLASK_SECRET_KEY",
            "local-development-secret"
        ),
        DATABASE=os.environ.get(
            "PORTAL_DATABASE",
            str(Path(__file__).parent / "data" / "submissions.db")
        ),
        TESTING=False
    )

    if config:
        app.config.update(config)

    # Create database directory
    Path(app.config["DATABASE"]).parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Database connection
    def db_connection():

        con = sqlite3.connect(app.config["DATABASE"])
        con.row_factory = sqlite3.Row

        return con

    # Create submissions table
    with closing(db_connection()) as con:
        with con:
            con.execute("""
                CREATE TABLE IF NOT EXISTS submissions (

                    id INTEGER PRIMARY KEY AUTOINCREMENT,

                    student_name TEXT NOT NULL,

                    registration_number TEXT NOT NULL,

                    assignment_title TEXT NOT NULL,

                    submission_url TEXT NOT NULL,

                    submitted_at TEXT NOT NULL
                    DEFAULT (datetime('now'))

                )
            """)

    # -------------------------------
    # 3. Homepage route
    # -------------------------------
    @app.get("/")
    def home():

        with closing(db_connection()) as con:

            submissions = con.execute(
                "SELECT * FROM submissions ORDER BY id DESC"
            ).fetchall()

        return render_template(
            "index.html",
            submissions=submissions,
            errors={},
            old={}
        )

    # -------------------------------
    # 4. Submission route
    # -------------------------------
    @app.post("/submit")
    def submit():

        values, errors = validate_submission(request.form)

        # Reject invalid submissions
        if errors:

            with closing(db_connection()) as con:

                submissions = con.execute(
                    "SELECT * FROM submissions ORDER BY id DESC"
                ).fetchall()

            return render_template(
                "index.html",
                submissions=submissions,
                errors=errors,
                old=values
            ), 400

        # Save valid submission
        with closing(db_connection()) as con:
            with con:

                con.execute("""
                    INSERT INTO submissions
                    (
                        student_name,
                        registration_number,
                        assignment_title,
                        submission_url
                    )
                    VALUES (?, ?, ?, ?)
                """, tuple(values[x] for x in FIELDS))

        flash(
            "Assignment submitted successfully!",
            "success"
        )

        return redirect(url_for("home"), code=303)

    return app


# -------------------------------
# 5. Start application
# -------------------------------
if __name__ == "__main__":

    app = create_app()

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
