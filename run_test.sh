#!/bin/bash
# run_test.sh - Test Runner Script for Linux/macOS
# Runs security tests on input.py and input_backup.py

set -e

echo "=========================================="
echo "  Security Test Runner - Linux/macOS"
echo "=========================================="
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Set environment variables for testing
export MASTER_KEY="test-32-character-secret-key!!!"
export SYNC_TOKEN="test-sync-token-12345"
export DB_NAME="test_app_vault.db"
export DB_USER="test_user"
export DB_PASS="test_password"

# Determine Python command
if command -v python3 &> /dev/null; then
    PYTHON_CMD=python3
else
    PYTHON_CMD=python
fi

OVERALL_STATUS=0

echo "Testing input_backup.py (original vulnerable version)..."
echo "--------------------------------------------------------"
if $PYTHON_CMD -c "
import sys
sys.path.insert(0, '.')

# Test 1: Check for hardcoded secrets
with open('input_backup.py', 'r') as f:
    content = f.read()

issues = []
if 'MOCK_KEY_' in content:
    issues.append('Hardcoded MASTER_KEY found')
if 'MOCK_PWD_' in content:
    issues.append('Hardcoded database password found')
if 'MOCK_TOKEN_' in content:
    issues.append('Hardcoded sync token found')
if 'pickle.load' in content:
    issues.append('Insecure pickle deserialization found')
if 'AES.MODE_ECB' in content:
    issues.append('Weak ECB encryption mode found')
if 'os.system(' in content:
    issues.append('Potential command injection via os.system')
if \"% username\" in content or \"%s\" in content:
    issues.append('Potential SQL injection found')
if 'hashlib.md5' in content:
    issues.append('Weak MD5 hashing found')

if issues:
    print('VULNERABILITIES DETECTED in input_backup.py:')
    for issue in issues:
        print(f'  - {issue}')
    sys.exit(1)  # Expected to fail - this is the vulnerable version
else:
    print('No vulnerabilities detected')
    sys.exit(0)
" 2>&1; then
    echo -e "${GREEN}input_backup.py: No vulnerabilities found (unexpected)${NC}"
else
    echo -e "${YELLOW}input_backup.py: Vulnerabilities detected (expected for backup)${NC}"
fi

echo ""
echo "Testing input.py (secured version)..."
echo "--------------------------------------"

# Test the secured version
if $PYTHON_CMD -c "
import sys
sys.path.insert(0, '.')

# Test 1: Check that hardcoded secrets are removed
with open('input.py', 'r') as f:
    content = f.read()

issues = []
if 'MOCK_KEY_' in content:
    issues.append('Hardcoded MASTER_KEY still present')
if 'MOCK_PWD_' in content:
    issues.append('Hardcoded database password still present')
if 'MOCK_TOKEN_' in content:
    issues.append('Hardcoded sync token still present')
if 'pickle.load' in content:
    issues.append('Insecure pickle deserialization still present')
if 'AES.MODE_ECB' in content:
    issues.append('Weak ECB encryption mode still present')
if 'os.system(' in content:
    issues.append('os.system still used (command injection risk)')
if \"% username\" in content and 'parameterized' not in content.lower():
    issues.append('SQL injection vulnerability still present')
if 'hashlib.md5' in content and 'sha256' not in content.lower():
    issues.append('Weak MD5 hashing still used')

# Check for security improvements
improvements = []
if 'os.environ.get' in content:
    improvements.append('Environment variables used for secrets')
if 'json.load' in content:
    improvements.append('JSON used instead of pickle')
if 'AES.MODE_CBC' in content or 'AES.MODE_GCM' in content:
    improvements.append('Secure AES mode implemented')
if 'subprocess.run' in content and 'shell=False' in content:
    improvements.append('Safe subprocess execution')
if 'cursor.execute(query, (' in content:
    improvements.append('Parameterized SQL queries')
if 'sha256' in content:
    improvements.append('SHA-256 hashing used')
if '_is_safe_path' in content or 'realpath' in content:
    improvements.append('Path traversal protection')

print('Security Check Results for input.py:')
print('')

if issues:
    print('ISSUES REMAINING:')
    for issue in issues:
        print(f'  [FAIL] {issue}')
    
if improvements:
    print('SECURITY IMPROVEMENTS:')
    for imp in improvements:
        print(f'  [PASS] {imp}')

if issues:
    sys.exit(1)
else:
    print('')
    print('All security checks passed!')
    sys.exit(0)
" 2>&1; then
    echo -e "${GREEN}input.py: All security tests PASSED${NC}"
    SECURED_STATUS=0
else
    echo -e "${RED}input.py: Security tests FAILED${NC}"
    SECURED_STATUS=1
    OVERALL_STATUS=1
fi

echo ""
echo "=========================================="
if [ $SECURED_STATUS -eq 0 ]; then
    echo -e "${GREEN}  TEST PASSED${NC}"
    echo "  The secured input.py has passed all security checks."
    exit 0
else
    echo -e "${RED}  TEST FAILED${NC}"
    echo "  The secured input.py still has security issues."
    exit 1
fi
