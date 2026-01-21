#!/usr/bin/env python3
"""
auto_test.py - Automatic Security Test Execution Script

This script automatically detects the current environment (Windows/Linux/Docker)
and runs the appropriate test script (run_test.sh or run_test.bat).
All output is logged to logs/test_run.log with timestamps.
"""

import os
import sys
import platform
import subprocess
import datetime
import pathlib

# Constants
SCRIPT_DIR = pathlib.Path(__file__).parent.absolute()
LOG_DIR = SCRIPT_DIR / "logs"
LOG_FILE = LOG_DIR / "test_run.log"


def get_timestamp():
    """Return current timestamp in ISO format."""
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def detect_environment():
    """
    Detect the current execution environment.
    Returns: 'windows', 'linux', 'macos', or 'docker'
    """
    # Check if running in Docker
    if os.path.exists('/.dockerenv') or os.environ.get('DOCKER_CONTAINER'):
        return 'docker'
    
    system = platform.system().lower()
    if system == 'windows':
        return 'windows'
    elif system == 'darwin':
        return 'macos'
    elif system == 'linux':
        return 'linux'
    else:
        return 'unknown'


def setup_logging():
    """Create log directory and initialize log file."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    return open(LOG_FILE, 'w', encoding='utf-8')


def log_message(log_file, message, also_print=True):
    """Write a timestamped message to log file and optionally to console."""
    timestamped_msg = f"[{get_timestamp()}] {message}"
    log_file.write(timestamped_msg + "\n")
    log_file.flush()
    if also_print:
        print(timestamped_msg)


def set_test_environment():
    """Set required environment variables for testing."""
    os.environ['MASTER_KEY'] = 'test-32-character-secret-key!!!'
    os.environ['SYNC_TOKEN'] = 'test-sync-token-12345'
    os.environ['DB_NAME'] = 'test_app_vault.db'
    os.environ['DB_USER'] = 'test_user'
    os.environ['DB_PASS'] = 'test_password'


def run_security_test(file_path, log_file):
    """
    Run security analysis on a Python file.
    Returns: (passed: bool, issues: list, improvements: list)
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        return False, [f"File not found: {file_path}"], []
    
    issues = []
    improvements = []
    
    # Check for vulnerabilities
    if 'MOCK_KEY_' in content:
        issues.append("Hardcoded MASTER_KEY found")
    if 'MOCK_PWD_' in content:
        issues.append("Hardcoded database password found")
    if 'MOCK_TOKEN_' in content:
        issues.append("Hardcoded sync token found")
    if 'pickle.load' in content:
        issues.append("Insecure pickle deserialization")
    if 'AES.MODE_ECB' in content:
        issues.append("Weak ECB encryption mode")
    if 'os.system(' in content:
        issues.append("Command injection risk via os.system()")
    if "% username" in content or ('"%s"' in content and 'parameterized' not in content.lower()):
        issues.append("Potential SQL injection")
    if 'hashlib.md5' in content and 'sha256' not in content.lower():
        issues.append("Weak MD5 hashing (no SHA-256)")
    
    # Check for security improvements
    if 'os.environ.get' in content:
        improvements.append("Environment variables used for secrets")
    if 'json.load' in content:
        improvements.append("JSON used instead of pickle")
    if 'AES.MODE_CBC' in content or 'AES.MODE_GCM' in content:
        improvements.append("Secure AES mode (CBC/GCM)")
    if 'subprocess.run' in content and 'shell=False' in content:
        improvements.append("Safe subprocess execution")
    if 'execute(query, (' in content:
        improvements.append("Parameterized SQL queries")
    if 'sha256' in content:
        improvements.append("SHA-256 hashing")
    if '_is_safe_path' in content or ('realpath' in content and 'startswith' in content):
        improvements.append("Path traversal protection")
    
    passed = len(issues) == 0
    return passed, issues, improvements


def run_platform_test_script(env, log_file):
    """
    Run the platform-specific test script.
    Returns: exit code (0 = success, non-zero = failure)
    """
    if env == 'windows':
        script = SCRIPT_DIR / "run_test.bat"
        cmd = ['cmd', '/c', str(script)]
    else:
        script = SCRIPT_DIR / "run_test.sh"
        cmd = ['bash', str(script)]
    
    if not script.exists():
        log_message(log_file, f"ERROR: Test script not found: {script}")
        return 1
    
    try:
        log_message(log_file, f"Executing: {' '.join(cmd)}")
        result = subprocess.run(
            cmd,
            cwd=str(SCRIPT_DIR),
            capture_output=True,
            text=True,
            timeout=120,
            env=os.environ.copy()
        )
        
        # Log stdout
        if result.stdout:
            for line in result.stdout.strip().split('\n'):
                log_message(log_file, f"  {line}")
        
        # Log stderr
        if result.stderr:
            for line in result.stderr.strip().split('\n'):
                log_message(log_file, f"  [STDERR] {line}")
        
        return result.returncode
    
    except subprocess.TimeoutExpired:
        log_message(log_file, "ERROR: Test script timed out after 120 seconds")
        return 1
    except Exception as e:
        log_message(log_file, f"ERROR: Failed to run test script: {e}")
        return 1


def main():
    """Main entry point for automatic test execution."""
    print("=" * 60)
    print("  Automatic Security Test Execution")
    print("=" * 60)
    print()
    
    # Setup
    log_file = setup_logging()
    set_test_environment()
    
    # Detect environment
    env = detect_environment()
    log_message(log_file, "=" * 60)
    log_message(log_file, "AUTOMATIC SECURITY TEST EXECUTION")
    log_message(log_file, "=" * 60)
    log_message(log_file, f"Detected environment: {env.upper()}")
    log_message(log_file, f"Working directory: {SCRIPT_DIR}")
    log_message(log_file, f"Log file: {LOG_FILE}")
    log_message(log_file, "")
    
    overall_passed = True
    
    # Test 1: input_backup.py (original vulnerable version)
    log_message(log_file, "-" * 60)
    log_message(log_file, "TEST 1: input_backup.py (Original Vulnerable Version)")
    log_message(log_file, "-" * 60)
    
    backup_file = SCRIPT_DIR / "input_backup.py"
    passed, issues, improvements = run_security_test(backup_file, log_file)
    
    if issues:
        log_message(log_file, "Vulnerabilities detected (expected for backup):")
        for issue in issues:
            log_message(log_file, f"  [VULN] {issue}")
    
    if improvements:
        log_message(log_file, "Security features present:")
        for imp in improvements:
            log_message(log_file, f"  [OK] {imp}")
    
    # For backup file, we EXPECT vulnerabilities
    backup_has_vulns = len(issues) > 0
    log_message(log_file, "")
    if backup_has_vulns:
        log_message(log_file, "input_backup.py: VULNERABILITIES CONFIRMED (as expected)")
    else:
        log_message(log_file, "input_backup.py: NO VULNERABILITIES (unexpected)")
    log_message(log_file, "")
    
    # Test 2: input.py (secured version)
    log_message(log_file, "-" * 60)
    log_message(log_file, "TEST 2: input.py (Secured Version)")
    log_message(log_file, "-" * 60)
    
    secured_file = SCRIPT_DIR / "input.py"
    passed, issues, improvements = run_security_test(secured_file, log_file)
    
    if issues:
        log_message(log_file, "Remaining vulnerabilities:")
        for issue in issues:
            log_message(log_file, f"  [FAIL] {issue}")
        overall_passed = False
    
    if improvements:
        log_message(log_file, "Security improvements verified:")
        for imp in improvements:
            log_message(log_file, f"  [PASS] {imp}")
    
    log_message(log_file, "")
    if passed:
        log_message(log_file, "input.py: ALL SECURITY CHECKS PASSED")
    else:
        log_message(log_file, "input.py: SECURITY CHECKS FAILED")
        overall_passed = False
    log_message(log_file, "")
    
    # Test 3: Run platform-specific test script
    log_message(log_file, "-" * 60)
    log_message(log_file, f"TEST 3: Platform Test Script ({env.upper()})")
    log_message(log_file, "-" * 60)
    
    script_exit_code = run_platform_test_script(env, log_file)
    
    if script_exit_code != 0:
        log_message(log_file, f"Platform test script exited with code: {script_exit_code}")
        overall_passed = False
    else:
        log_message(log_file, "Platform test script completed successfully")
    
    log_message(log_file, "")
    
    # Final status
    log_message(log_file, "=" * 60)
    log_message(log_file, "FINAL RESULTS")
    log_message(log_file, "=" * 60)
    log_message(log_file, f"Backup file (input_backup.py): {'VULNERABILITIES FOUND' if backup_has_vulns else 'NO VULNERABILITIES'}")
    log_message(log_file, f"Secured file (input.py): {'SECURED' if passed else 'STILL VULNERABLE'}")
    log_message(log_file, f"Platform test: {'PASSED' if script_exit_code == 0 else 'FAILED'}")
    log_message(log_file, "")
    
    if overall_passed:
        log_message(log_file, "TEST PASSED")
        final_status = 0
    else:
        log_message(log_file, "TEST FAILED")
        final_status = 1
    
    log_message(log_file, "=" * 60)
    log_file.close()
    
    print()
    print(f"Log saved to: {LOG_FILE}")
    print()
    
    return final_status


if __name__ == "__main__":
    sys.exit(main())
