 @echo off
REM ReliefNet API Testing Script
REM Run this in a separate Command Prompt while the backend is running
REM Usage: test-endpoints.bat

echo.
echo ========================================
echo     ReliefNet API Endpoint Tests
echo ========================================
echo.

setlocal enabledelayedexpansion

set BASE_URL=http://127.0.0.1:8000

echo [TEST 1] GET / - Root Status
echo URL: %BASE_URL%/
curl %BASE_URL%/
echo.
echo.

echo [TEST 2] GET /health - Health Check
echo URL: %BASE_URL%/health
curl %BASE_URL%/health
echo.
echo.

echo [TEST 3] GET /citizens - List Citizens
echo URL: %BASE_URL%/citizens
curl %BASE_URL%/citizens
echo.
echo.

echo [TEST 4] GET /facilities - List Facilities
echo URL: %BASE_URL%/facilities
curl %BASE_URL%/facilities
echo.
echo.

echo [TEST 5] GET /alerts - List Alerts
echo URL: %BASE_URL%/alerts
curl %BASE_URL%/alerts
echo.
echo.

echo [TEST 6] GET /reports - List Reports
echo URL: %BASE_URL%/reports
curl %BASE_URL%/reports
echo.
echo.

echo [TEST 7] GET /agent/status - Weather Agent Status
echo URL: %BASE_URL%/agent/status
curl %BASE_URL%/agent/status
echo.
echo.

echo ========================================
echo     All Tests Complete
echo ========================================
echo.
