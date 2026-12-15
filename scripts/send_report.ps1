
param(

    [string]$XmlPath = "artifacts/pytest-results.xml",

    [string]$ReceiverUrl = "http://127.0.0.1:8765/report"

)


$ErrorActionPreference = "Stop"


# ------------------------------------
# 1. Check if XML report exists
# ------------------------------------

if (-not (Test-Path -LiteralPath $XmlPath)) {

    Write-Error "Pytest XML report not found: $XmlPath"

    exit 1

}


# ------------------------------------
# 2. Read XML report
# ------------------------------------

[xml]$xml = Get-Content -LiteralPath $XmlPath -Raw

$testCases = @($xml.SelectNodes("//testcase"))

$testResults = [System.Collections.Generic.List[object]]::new()


# ------------------------------------
# 3. Extract individual test results
# ------------------------------------

foreach ($case in $testCases) {

    $testName = $case.GetAttribute("name")

    $className = $case.GetAttribute("classname")

    $result = "passed"

    $failureMessage = $null


    $failureNode = $case.SelectSingleNode("failure")

    $errorNode = $case.SelectSingleNode("error")

    $skippedNode = $case.SelectSingleNode("skipped")


    if ($null -ne $failureNode) {

        $result = "failed"

        $failureMessage = $failureNode.GetAttribute("message")

        if ($failureNode.InnerText.Trim()) {

            $failureMessage += "`n" + $failureNode.InnerText.Trim()

        }

    }
    elseif ($null -ne $errorNode) {

        $result = "failed"

        $failureMessage = $errorNode.GetAttribute("message")

        if ($errorNode.InnerText.Trim()) {

            $failureMessage += "`n" + $errorNode.InnerText.Trim()

        }

    }
    elseif ($null -ne $skippedNode) {

        $result = "skipped"

        $failureMessage = $skippedNode.GetAttribute("message")

    }


    $displayName = $testName

    if ($className) {

        $displayName = "$className::$testName"

    }


    $testResults.Add(

        [ordered]@{

            name = $displayName

            result = $result

            failure_message = $failureMessage

        }

    )

}


# ------------------------------------
# 4. Calculate test statistics
# ------------------------------------

$totalTests = $testResults.Count

$passedTests = @(
    $testResults | Where-Object { $_.result -eq "passed" }
).Count

$failedTests = @(
    $testResults | Where-Object { $_.result -eq "failed" }
).Count

$skippedTests = @(
    $testResults | Where-Object { $_.result -eq "skipped" }
).Count


if ($failedTests -gt 0) {

    $overallStatus = "failed"

}
elseif ($totalTests -eq 0) {

    $overallStatus = "error"

}
else {

    $overallStatus = "passed"

}


# ------------------------------------
# 5. Collect GitHub metadata
# ------------------------------------

$repository = $env:GITHUB_REPOSITORY

if (-not $repository) {
    $repository = "local/manual"
}

$branch = $env:GITHUB_REF_NAME

if (-not $branch) {
    $branch = "local"
}

$commitSHA = $env:GITHUB_SHA

if (-not $commitSHA) {
    $commitSHA = "local"
}

$runID = $env:GITHUB_RUN_ID

if (-not $runID) {
    $runID = "local-manual"
}


# ------------------------------------
# 6. Build final JSON report
# ------------------------------------

$report = [ordered]@{

    repository_name = $repository

    branch = $branch

    commit_sha = $commitSHA

    pipeline_run_id = $runID

    execution_timestamp = (
        [DateTime]::UtcNow.ToString("o")
    )

    tests = @($testResults.ToArray())

    total_tests = $totalTests

    passed_tests = $passedTests

    failed_tests = $failedTests

    skipped_tests = $skippedTests

    overall_status = $overallStatus

}


$json = $report | ConvertTo-Json -Depth 10


# ------------------------------------
# 7. Send report to local receiver
# ------------------------------------

$body = [System.Text.Encoding]::UTF8.GetBytes($json)


Write-Host "Sending test report to localhost..."

$response = Invoke-RestMethod `
    -Uri $ReceiverUrl `
    -Method POST `
    -ContentType "application/json; charset=utf-8" `
    -Body $body


Write-Host $response.message

Write-Host "--------------------------------"

Write-Host "Repository: $repository"

Write-Host "Commit: $commitSHA"

Write-Host "Pipeline Run: $runID"

Write-Host "Total Tests: $totalTests"

Write-Host "Passed: $passedTests"

Write-Host "Failed: $failedTests"

Write-Host "Overall Status: $overallStatus"

Write-Host "--------------------------------"
