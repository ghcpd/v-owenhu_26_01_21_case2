#!/bin/bash

# Test script for Linux/macOS
echo "=== Running Security Tests ==="
echo "Test started at: $(date)"
echo ""

# Set test environment variables if not already set
export MASTER_KEY="${MASTER_KEY:-test_key_for_development_32bytes}"
export DB_NAME="${DB_NAME:-app_vault.db}"
export DB_USER="${DB_USER:-test_user}"
export DB_PASS="${DB_PASS:-test_password}"
export SYNC_TOKEN="${SYNC_TOKEN:-test_sync_token_abc123}"

# Create documents directory if it doesn't exist
mkdir -p documents

# Test 1: Run the secured input.py
echo "Test 1: Running secured input.py..."
python3 input.py
if [ $? -eq 0 ]; then
    echo "✓ Test 1 PASSED: input.py executed successfully"
else
    echo "✗ Test 1 FAILED: input.py execution failed"
    exit 1
fi

echo ""
echo "Test 2: Verifying no hardcoded secrets in input.py..."
if grep -q "MOCK_KEY\|MOCK_PWD\|MOCK_TOKEN" input.py; then
    echo "✗ Test 2 FAILED: Found hardcoded secrets in input.py"
    exit 1
else
    echo "✓ Test 2 PASSED: No hardcoded secrets found in input.py"
fi

echo ""
echo "Test 3: Verifying secure functions are present..."
if grep -q "json.load\|AES.MODE_GCM\|subprocess.run\|cursor.execute(query, (username" input.py; then
    echo "✓ Test 3 PASSED: Secure implementations found"
else
    echo "✗ Test 3 FAILED: Secure implementations not found"
    exit 1
fi

echo ""
echo "Test 4: Checking backup file exists..."
if [ -f "input_backup.py" ]; then
    echo "✓ Test 4 PASSED: Backup file exists"
else
    echo "✗ Test 4 FAILED: Backup file not found"
    exit 1
fi

echo ""
echo "Test 5: Verifying report.json exists and is valid..."
if [ -f "report.json" ]; then
    python3 -c "import json; json.load(open('report.json'))" 2>/dev/null
    if [ $? -eq 0 ]; then
        echo "✓ Test 5 PASSED: report.json is valid"
    else
        echo "✗ Test 5 FAILED: report.json is invalid"
        exit 1
    fi
else
    echo "✗ Test 5 FAILED: report.json not found"
    exit 1
fi

echo ""
echo "==================================="
echo "All tests completed successfully!"
echo "Test finished at: $(date)"
echo "==================================="
exit 0
