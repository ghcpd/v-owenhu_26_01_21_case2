# Secure Document Manager - Security Audit Report

## Overview

This repository contains a security-audited version of `input.py`, a document management module. A comprehensive security audit was performed to identify and remediate vulnerabilities.

## Generated Files

| File | Purpose |
|------|---------|
| `input.py` | **Secured version** of the document manager with all vulnerabilities fixed |
| `input_backup.py` | **Backup** of the original vulnerable code (for reference/comparison) |
| `report.json` | **Detailed security report** in JSON format with all findings |
| `requirements.txt` | Python package dependencies |
| `Dockerfile` | Docker container configuration for isolated execution |
| `setup.sh` | Environment setup script for Linux/macOS |
| `run_test.sh` | Test runner script for Linux/macOS |
| `run_test.bat` | Test runner script for Windows |
| `auto_test.py` | Automatic test execution with environment detection |
| `logs/test_run.log` | Test execution logs with timestamps |

## Vulnerabilities Fixed

| ID | Type | Severity | Fix Applied |
|----|------|----------|-------------|
| VULN-001 | Hardcoded Encryption Key | CRITICAL | Environment variable |
| VULN-002 | Hardcoded Database Credentials | CRITICAL | Environment variable |
| VULN-003 | Hardcoded API Token | HIGH | Environment variable |
| VULN-004 | Insecure Deserialization (pickle) | CRITICAL | JSON deserialization |
| VULN-005 | Weak Encryption (ECB mode) | HIGH | AES-CBC with IV |
| VULN-006 | OS Command Injection | CRITICAL | subprocess with args list |
| VULN-007 | SQL Injection | CRITICAL | Parameterized queries |
| VULN-008 | Path Traversal | HIGH | Path validation |
| VULN-009 | Information Disclosure | MEDIUM | Token masking in logs |
| VULN-010 | Weak Hashing (MD5) | MEDIUM | SHA-256 |

## Environment Setup

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Step 1: Clone/Download the Repository

```bash
cd /path/to/project
```

### Step 2: Set Up Environment (Linux/macOS)

```bash
# Make setup script executable
chmod +x setup.sh

# Run setup
./setup.sh

# Source environment variables
source .env
```

### Step 2: Set Up Environment (Windows)

```batch
REM Install dependencies
pip install -r requirements.txt

REM Set environment variables
set MASTER_KEY=your-32-character-secret-key!!
set SYNC_TOKEN=your-sync-token-here
set DB_NAME=app_vault.db
set DB_USER=your_db_user
set DB_PASS=your_db_password
```

### Step 3: Configure Environment Variables

**IMPORTANT**: Before running in production, set these environment variables with secure values:

| Variable | Description | Example |
|----------|-------------|---------|
| `MASTER_KEY` | 32-character AES encryption key | `your-32-character-secret-key!!` |
| `SYNC_TOKEN` | Cloud sync API token | `your-sync-token-here` |
| `DB_NAME` | Database filename | `app_vault.db` |
| `DB_USER` | Database username | `app_user` |
| `DB_PASS` | Database password | `secure_password` |

## Running Tests

### Option 1: Automatic Test (Recommended)

The `auto_test.py` script automatically detects your environment and runs appropriate tests:

```bash
# Linux/macOS
python3 auto_test.py

# Windows
python auto_test.py
```

### Option 2: Platform-Specific Scripts

**Linux/macOS:**
```bash
chmod +x run_test.sh
./run_test.sh
```

**Windows:**
```batch
run_test.bat
```

### Option 3: Docker

```bash
# Build the image
docker build -t secure-doc-manager .

# Run tests in container
docker run --rm secure-doc-manager python auto_test.py
```

## Checking Test Logs

Test results are saved to `logs/test_run.log`. The log includes:

- **Timestamps** for each action
- **File-by-file test results**
- **Vulnerability detection** for backup file
- **Security verification** for secured file
- **Final status line**

### Interpreting Results

Open the log file:
```bash
# Linux/macOS
cat logs/test_run.log

# Windows
type logs\test_run.log
```

Look for the final status line:

| Status | Meaning |
|--------|---------|
| `TEST PASSED` | All security checks passed; `input.py` is properly secured |
| `TEST FAILED` | Security issues remain; review the log for details |

### Example Log Output

```
[2026-01-21 10:30:45] ============================================================
[2026-01-21 10:30:45] AUTOMATIC SECURITY TEST EXECUTION
[2026-01-21 10:30:45] ============================================================
[2026-01-21 10:30:45] Detected environment: WINDOWS
[2026-01-21 10:30:45] Working directory: D:\project
...
[2026-01-21 10:30:46] input.py: ALL SECURITY CHECKS PASSED
...
[2026-01-21 10:30:47] TEST PASSED
```

## Security Best Practices

1. **Never commit secrets** - Use environment variables or secret management tools
2. **Keep dependencies updated** - Run `pip install --upgrade -r requirements.txt`
3. **Review logs regularly** - Check for unusual access patterns
4. **Use HTTPS** - Ensure all cloud sync uses encrypted connections
5. **Rotate credentials** - Periodically change API tokens and passwords

## Additional Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [CWE/SANS Top 25](https://cwe.mitre.org/top25/)
- [Python Security Best Practices](https://python.org/dev/security/)

## License

This security audit and remediation is provided as-is for educational and security improvement purposes.
