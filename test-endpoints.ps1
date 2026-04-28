# ReliefNet API Testing Script (PowerShell)
# Run this in a separate PowerShell while the backend is running
# Usage: .\test-endpoints.ps1

$BaseURL = "http://127.0.0.1:8000"
$ErrorActionPreference = "Continue"

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "     ReliefNet API Endpoint Tests" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

$tests = @(
    @{ Number = 1; Endpoint = "/"; Description = "Root Status" },
    @{ Number = 2; Endpoint = "/health"; Description = "Health Check" },
    @{ Number = 3; Endpoint = "/citizens"; Description = "List Citizens" },
    @{ Number = 4; Endpoint = "/facilities"; Description = "List Facilities" },
    @{ Number = 5; Endpoint = "/alerts"; Description = "List Alerts" },
    @{ Number = 6; Endpoint = "/reports"; Description = "List Reports" },
    @{ Number = 7; Endpoint = "/agent/status"; Description = "Weather Agent Status" }
)

foreach ($test in $tests) {
    $url = "$BaseURL$($test.Endpoint)"
    Write-Host "[TEST $($test.Number)] GET $($test.Endpoint) - $($test.Description)" -ForegroundColor Cyan
    Write-Host "URL: $url" -ForegroundColor Gray
    
    try {
        $response = Invoke-WebRequest -Uri $url -Method Get -UseBasicParsing -TimeoutSec 10
        $json = $response.Content | ConvertFrom-Json -Depth 10
        Write-Host ($json | ConvertTo-Json -Depth 10) -ForegroundColor White
        Write-Host "Status: SUCCESS ($($response.StatusCode))" -ForegroundColor Green
    } catch {
        Write-Host "Status: FAILED - $($_.Exception.Message)" -ForegroundColor Red
    }
    
    Write-Host ""
    Write-Host ""
}

Write-Host "========================================" -ForegroundColor Green
Write-Host "     All Tests Complete" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
