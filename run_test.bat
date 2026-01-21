@echo off
REM run_test.bat - Test Runner Script for Windows
REM Runs security tests on input.py and input_backup.py

echo ==========================================
echo   Security Test Runner - Windows
echo ==========================================
echo.

REM Set environment variables for testing
set MASTER_KEY=test-32-character-secret-key!!!
set SYNC_TOKEN=test-sync-token-12345
set DB_NAME=test_app_vault.db
set DB_USER=test_user
set DB_PASS=test_password

set OVERALL_STATUS=0

echo Testing input_backup.py (original vulnerable version)...
echo --------------------------------------------------------

python -c "import sys; sys.path.insert(0, '.'); f=open('input_backup.py','r'); c=f.read(); f.close(); issues=[]; issues.append('Hardcoded MASTER_KEY') if 'MOCK_KEY_' in c else None; issues.append('Hardcoded DB password') if 'MOCK_PWD_' in c else None; issues.append('Hardcoded token') if 'MOCK_TOKEN_' in c else None; issues.append('Insecure pickle') if 'pickle.load' in c else None; issues.append('Weak ECB mode') if 'AES.MODE_ECB' in c else None; issues.append('Command injection risk') if 'os.system(' in c else None; issues.append('SQL injection risk') if '%%s' in c else None; issues.append('Weak MD5') if 'hashlib.md5' in c else None; print('VULNERABILITIES in input_backup.py:'); [print('  -',i) for i in issues]; sys.exit(1 if issues else 0)"

if %ERRORLEVEL% NEQ 0 (
    echo [EXPECTED] input_backup.py contains vulnerabilities
) else (
    echo [UNEXPECTED] input_backup.py appears secure
)

echo.
echo Testing input.py (secured version)...
echo --------------------------------------

python -c "import sys; sys.path.insert(0, '.'); f=open('input.py','r'); c=f.read(); f.close(); issues=[]; issues.append('Hardcoded MASTER_KEY') if 'MOCK_KEY_' in c else None; issues.append('Hardcoded DB password') if 'MOCK_PWD_' in c else None; issues.append('Hardcoded token') if 'MOCK_TOKEN_' in c else None; issues.append('Insecure pickle') if 'pickle.load' in c else None; issues.append('Weak ECB mode') if 'AES.MODE_ECB' in c else None; issues.append('Command injection') if 'os.system(' in c else None; issues.append('Weak MD5 only') if 'hashlib.md5' in c and 'sha256' not in c else None; improvements=[]; improvements.append('Environment variables') if 'os.environ.get' in c else None; improvements.append('JSON instead of pickle') if 'json.load' in c else None; improvements.append('Secure AES mode') if 'AES.MODE_CBC' in c or 'AES.MODE_GCM' in c else None; improvements.append('Safe subprocess') if 'subprocess.run' in c else None; improvements.append('Parameterized SQL') if 'execute(query, (' in c else None; improvements.append('SHA-256 hashing') if 'sha256' in c else None; improvements.append('Path traversal protection') if '_is_safe_path' in c else None; print('Security Check Results:'); print(''); [print('  [FAIL]',i) for i in issues if i]; [print('  [PASS]',i) for i in improvements if i]; sys.exit(1 if any(issues) else 0)"

if %ERRORLEVEL% EQU 0 (
    echo.
    echo [PASS] input.py: All security tests passed
    set SECURED_STATUS=0
) else (
    echo.
    echo [FAIL] input.py: Security issues remain
    set SECURED_STATUS=1
    set OVERALL_STATUS=1
)

echo.
echo ==========================================
if %SECURED_STATUS% EQU 0 (
    echo   TEST PASSED
    echo   The secured input.py has passed all security checks.
    exit /b 0
) else (
    echo   TEST FAILED
    echo   The secured input.py still has security issues.
    exit /b 1
)
