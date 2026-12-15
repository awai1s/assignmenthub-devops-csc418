
# AssignmentHub – DevOps Lab Mid

A Flask-based assignment submission portal with Docker and automated testing.

## Technologies

- Python
- Flask
- SQLite
- HTML/CSS
- Docker
- pytest
- GitHub Actions

## Project Structure

```text
AssignmentHub/
├── app.py
├── Dockerfile
├── compose.yaml
├── requirements.txt
├── templates/
│   └── index.html
├── static/
│   └── style.css
├── tests/
│   └── test_portal.py
├── data/
├── artifacts/
└── .github/
    └── workflows/
        └── ci.yml
```

## Run Application

Build and start the application:

```bash
docker compose up --build -d
```

Open:

http://localhost:5000

## Run Automated Tests

```bash
docker compose run --rm web python -m pytest -v tests --junitxml=artifacts/pytest-results.xml
```

## Stop Application

```bash
docker compose down
```

## Testing

The project contains six automated tests covering:

1. Valid assignment submission.
2. Missing registration number.
3. Invalid submission URL.
4. Missing student name.
5. Missing assignment title.
6. Missing submission URL.

## Continuous Integration

GitHub Actions automatically executes the test suite whenever code is pushed.

Test reports will be integrated with the local HTTP receiver in the reporting stage of this project.

## Developer

AssignmentHub – CSC418 DevOps Lab Mid
