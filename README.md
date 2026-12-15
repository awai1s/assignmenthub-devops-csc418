# AssignmentHub â€“ Jenkins CI Pipeline

**Course:** CSC418 â€“ DevOps for Cloud Computing
**Assignment:** 3 â€“ Jenkins Pipeline Automation and Controller-Agent Architecture
**Registration Number:** FA23-BAI-044

## 1. Project Overview

AssignmentHub is a Flask-based assignment submission portal. This project uses Jenkins to automatically test application changes whenever GitHub detects a repository update.

## 2. Technologies

- Python 3.12 / 3.13
- Flask
- SQLite
- Docker Desktop
- Jenkins LTS
- Jenkins Controller and Agent
- Git and GitHub
- pytest
- PowerShell

## 3. Project Structure

```text
AssignmentHub/
â”œâ”€â”€ app.py
â”œâ”€â”€ receiver.py
â”œâ”€â”€ Jenkinsfile
â”œâ”€â”€ Dockerfile
â”œâ”€â”€ compose.yaml
â”œâ”€â”€ requirements.txt
â”œâ”€â”€ README.md
â”œâ”€â”€ jenkins-agent/
â”‚   â””â”€â”€ Dockerfile
â”œâ”€â”€ scripts/
â”‚   â”œâ”€â”€ generate_report.py
â”‚   â”œâ”€â”€ send_report.py
â”‚   â””â”€â”€ send_report.ps1
â”œâ”€â”€ tests/
â”‚   â””â”€â”€ test_portal.py
â”œâ”€â”€ templates/
â”œâ”€â”€ static/
â”œâ”€â”€ artifacts/
â””â”€â”€ data/
```

## 4. GitHub Repository

Repository:

https://github.com/awai1s/assignmenthub-devops-csc418

Main branch: `main`

## 5. Jenkins Controller-Agent Architecture

Two independent Docker containers are used.

### Jenkins Controller

- Container: fa23-bai-044-jenkins-controller
- Image: jenkins/jenkins:lts-jdk21
- Port: 8080
- Executors: 0
- CPU limit: 2
- Memory limit: 2 GB
- Persistent volume: fa23-bai-044-jenkins-home

### Jenkins Agent

- Container: fa23-bai-044-jenkins-agent
- Custom image: fa23-bai-044-jenkins-agent:1.0
- Node: fa23-bai-044-linux
- Label: fa23-bai-044-linux
- Executors: 1
- CPU limit: 2
- Memory limit: 2 GB
- Workspace: /home/jenkins/agent
- Persistent volume: fa23-bai-044-agent-workspace

### Docker Network

fa23-bai-044-jenkins-network

The Controller manages jobs and scheduling, while the Agent executes pipeline stages.

## 6. Start the Flask Application

From the project directory:

```powershell
docker compose up -d web
```

Open:

http://localhost:5000

## 7. Local Report Receiver

The Flask report receiver must run directly on Windows, outside Docker.

Install Flask:

```powershell
python -m pip install "Flask>=3.1,<4"
```

Create the reports directory and configure its output:

```powershell
New-Item -ItemType Directory -Force reports | Out-Null

$env:REPORT_PATH = Join-Path (Get-Location) "reports\test-report.json"

python receiver.py
```

The receiver listens on:

http://127.0.0.1:5001

Health endpoint:

http://127.0.0.1:5001/health

The Jenkins Agent sends reports to:

http://host.docker.internal:5001/report

Keep the receiver running during pipeline execution.

## 8. Jenkins Pipeline Stages

The Jenkinsfile contains seven stages:

1. Checkout â€“ retrieves source code from GitHub.
2. Environment Check â€“ displays job, build and Agent information.
3. Install Dependencies â€“ installs Python packages.
4. Test â€“ executes automated pytest tests.
5. Generate Report â€“ creates JSON from actual JUnit XML results.
6. Archive Artifacts â€“ archives XML and JSON reports in Jenkins.
7. Send Report â€“ sends the JSON report to the Windows Flask receiver.

Failed tests cause the Jenkins build to be marked FAILED, while report generation, archival and delivery are still attempted.

## 9. Automated Tests

The project contains six automated test cases:

1. Valid assignment submission.
2. Missing registration number.
3. Invalid submission URL.
4. Missing student name.
5. Missing assignment title.
6. Missing submission URL.

Run tests locally with:

```powershell
docker exec assignmenthub-web python -m pytest -v tests
```

## 10. Automatic Pipeline Triggering

The Jenkins Pipeline job uses:

- Pipeline script from SCM.
- GitHub repository URL.
- Branch: */main.
- Script path: Jenkinsfile.
- SCM Polling to detect GitHub changes.

Configure the polling schedule in Jenkins Build Triggers.

## 11. JSON Report Contents

Each report contains:

- Repository name.
- Branch.
- Commit SHA.
- Pipeline run ID.
- Execution timestamp.
- Individual test results.
- Total tests.
- Passed tests.
- Failed tests.
- Skipped tests.
- Overall status.

Report location:

reports/test-report.json

## 12. Required Demonstrations

The final practical demonstration includes:

1. Separate Controller and Agent containers.
2. Controller executors set to zero.
3. Connected Agent.
4. Pipeline execution on the Agent.
5. Agent workspace files.
6. Jenkins build history and archived artifacts.
7. Agent stopped while Controller remains active.
8. Pipeline waiting in the queue.
9. Pipeline executing after Agent restart.
10. Docker CPU and memory monitoring.

Use:

```powershell
docker stats
```

## 13. Passing and Failing Builds

Three executions must be demonstrated:

- Original code: SUCCESS.
- Deliberately defective validation: FAILED.
- Corrected code: SUCCESS.

The report receiver must receive the JSON report after each execution, including the failed build.

## 14. Report Submission

Submit:

- GitHub repository URL.
- Jenkinsfile.
- README.
- Controller and Agent configuration evidence.
- Successful, failed and corrected build screenshots.
- Archived Jenkins artifacts.
- Received JSON reports.
- Agent queueing and restart evidence.

**Developer Registration:** FA23-BAI-044
