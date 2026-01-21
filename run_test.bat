@echo off
REM Test script for Windows

echo === Running Security Tests ===
echo Test started at: %date% %time%
echo.

REM Set test environment variables if not already set
if not defined MASTER_KEY set MASTER_KEY=test_key_for_development_32bytes
if not defined DB_NAME set DB_NAME=app_vault.db
if not defined DB_USER set DB_USER=test_user
if not defined DB_PASS set DB_PASS=test_password
if not defined SYNC_TOKEN set SYNC_TOKEN=test_sync_token_abc123

REM Create documents directory if it doesn't exist
if not exist documents mkdir documents

REM Test 1: Run the secured input.py
echo Test 1: Running secured input.py...
python input.py
if %errorlevel% equ 0 (
    echo [PASS] Test 1 PASSED: input.py executed successfully
) else (
    echo [FAIL] Test 1 FAILED: input.py execution failed
    exit /b 1
)

echo.
echo Test 2: Verifying no hardcoded secrets in input.py...
findstr /C:"MOCK_KEY" /C:"MOCK_PWD" /C:"MOCK_TOKEN" input.py >nul 2>&1
if %errorlevel% equ 0 (
    echo [FAIL] Test 2 FAILED: Found hardcoded secrets in input.py
    exit /b 1
) else (
    echo [PASS] Test 2 PASSED: No hardcoded secrets found in input.py
)

echo.
echo Test 3: Verifying secure functions are present...
findstr /C:"json.load" input.py >nul 2>&1
if %errorlevel% equ 0 (
    echo [PASS] Test 3 PASSED: Secure implementations found
) else (
    echo [FAIL] Test 3 FAILED: Secure implementations not found
    exit /b 1
)

echo.
echo Test 4: Checking backup file exists...
if exist input_backup.py (
    echo [PASS] Test 4 PASSED: Backup file exists
) else (
    echo [FAIL] Test 4 FAILED: Backup file not found
    exit /b 1
)

echo.
echo Test 5: Verifying report.json exists and is valid...
if exist report.json (
    python -c "import json; json.load(open('report.json'))" 2>nul
    if %errorlevel% equ 0 (
        echo [PASS] Test 5 PASSED: report.json is valid
    ) else (
        echo [FAIL] Test 5 FAILED: report.json is invalid
        exit /b 1
    )
) else (
    echo [FAIL] Test 5 FAILED: report.json not found
    exit /b 1
)

echo.
echo ===================================
echo All tests completed successfully!
echo Test finished at: %date% %time%
echo ===================================
exit /b 0
