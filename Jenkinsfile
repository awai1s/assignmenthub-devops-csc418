pipeline {
    agent {
        label 'fa23-bai-044-linux'
    }

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    triggers {
        pollSCM('H/2 * * * *')
    }

    environment {
        RECEIVER_URL = 'http://host.docker.internal:5001/report'
    }

    stages {

        stage('Checkout') {
            steps {
                checkout scm
            }
        }

        stage('Environment Check') {
            steps {
                sh '''
                    echo "Job Name: $JOB_NAME"
                    echo "Build Number: $BUILD_NUMBER"
                    echo "Agent Name: $NODE_NAME"
                    echo "Hostname: $(hostname)"
                    python3 --version
                    git --version
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                sh '''
                    mkdir -p artifacts reports
                    python3 -m venv .venv
                    . .venv/bin/activate
                    python -m pip install --disable-pip-version-check --retries 5 --timeout 120 -r requirements.txt
                '''
            }
        }

        stage('Test') {
            steps {
                script {
                    int testExitCode = sh(
                        script: '''
                            . .venv/bin/activate
                            set +e
                            python -m pytest -v tests --junitxml=artifacts/pytest-results.xml
                            test_exit_code=$?
                            printf '%s\\n' "$test_exit_code" > artifacts/pytest-exit-code.txt
                            exit "$test_exit_code"
                        ''',
                        returnStatus: true
                    )

                    if (testExitCode != 0) {
                        catchError(
                            buildResult: 'FAILURE',
                            stageResult: 'FAILURE'
                        ) {
                            error("Automated tests failed with exit code ${testExitCode}")
                        }
                    }
                }
            }
        }

        stage('Generate Report') {
            steps {
                sh '''
                    . .venv/bin/activate
                    python scripts/generate_report.py \
                        --xml artifacts/pytest-results.xml \
                        --output reports/test-report.json \
                        --exit-code-file artifacts/pytest-exit-code.txt
                '''
            }
        }

        stage('Archive Artifacts') {
            steps {
                archiveArtifacts(
                    artifacts: 'artifacts/pytest-results.xml,artifacts/pytest-exit-code.txt,reports/test-report.json',
                    fingerprint: true
                )
            }
        }

        stage('Send Report') {
            steps {
                sh '''
                    . .venv/bin/activate
                    python scripts/send_report.py \
                        --report reports/test-report.json \
                        --url "$RECEIVER_URL"
                '''
            }
        }
    }

    post {
        always {
            echo "Pipeline execution completed."
            echo "Final build result: ${currentBuild.currentResult}"
        }
    }
}