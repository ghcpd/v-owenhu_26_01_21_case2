# Secure Audit & Remediation Summary

## 📁 Project Contents
- `input.py` — ✅ **Hardened** DocumentManager implementation (env-driven secrets, safe crypto, parameterized SQL, path confinement, safe subprocess usage).
- `input_backup.py` — 🐞 **Original vulnerable** version retained for comparison/testing.
- `report.json` — 📄 Structured vulnerability report with lines, severities, and fixes.
- `requirements.txt` — 📦 Python dependencies (`cryptography`, `pycryptodome`).
- `setup.sh` — 🛠️ Linux/macOS setup script (creates venv, installs deps).
- `Dockerfile` — 🐳 Minimal image to reproduce environment and run tests.
- `run_test.sh` — ✅ Linux/macOS test runner (targets `input.py` or `input_backup.py` via `TARGET_FILE`).
- `run_test.bat` — ✅ Windows test runner (same behavior as above).
- `run_test_core.py` — 🔧 Shared test harness logic used by both scripts.
- `auto_test.py` — 🤖 Auto-detects OS/Docker, runs both backup & fixed tests, logs results.
- `logs/test_run.log` — 🧾 Persistent test log with timestamps and final statuses.

## 🚀 Quick Start (Linux/macOS)
1. **Setup environment**
   ```bash
   chmod +x setup.sh run_test.sh
   ./setup.sh
   ```
2. **Run tests manually**
   ```bash
   # Test vulnerable backup (expected to exhibit failures but exit 0 for demonstration)
   TARGET_FILE=input_backup.py ./run_test.sh

   # Test hardened version (expected to pass)
   TARGET_FILE=input.py ./run_test.sh
   ```
3. **Run automated tests**
   ```bash
   python auto_test.py
   ```

## 🪟 Quick Start (Windows)
1. **Install deps**
   ```powershell
   python -m pip install -r requirements.txt
   ```
2. **Run tests manually**
   ```powershell
   set TARGET_FILE=input_backup.py
   run_test.bat

   set TARGET_FILE=input.py
   run_test.bat
   ```
3. **Run automated tests**
   ```powershell
   python auto_test.py
   ```

## 🐳 Docker Usage
Build and run inside Docker (tests run by default):
```bash
docker build -t secure-doc-manager .
docker run --rm secure-doc-manager
```

## 🔧 Environment Variables
- `MASTER_KEY` / `MASTER_KEY_SALT` — Passphrase & salt for key derivation (required for `input.py` encryption/decryption).
- `SYNC_TOKEN` — Sync token (masked in logs).
- `DOC_STORAGE_PATH` — Storage directory for documents (defaults to `./documents`).
- `DB_NAME`, `DB_USER`, `DB_PASS` — Database settings (SQLite uses `DB_NAME`).

> 💡 For tests, these are auto-set as needed in `run_test_core.py` for the secure variant.

## 🧪 Tests & Expectations
- **`input_backup.py`**: Expected to *fail* at least one security check (SQL injection, path traversal, command injection, or encryption error). The test harness treats these failures as confirmation of vulnerabilities and exits **0** to illustrate issues.
- **`input.py`**: Expected to pass all checks (parameterized SQL, path confinement, safe subprocess, SHA-256 hashing, Fernet encryption/decryption). Any failure yields non-zero exit.

## 📜 Logs & Interpretation
- Logs are written to `logs/test_run.log` with sections:
  - `===== TEST START <timestamp> target=<file> =====`
  - Test outputs per check (`PASS`/`FAIL`)
  - `===== TEST END ... status=TEST PASSED|TEST FAILED exit_code=<code> =====`
- `auto_test.py` prints final `TEST PASSED` or `TEST FAILED` to stdout and mirrors statuses into the log.

## 🔐 Security Notes (Highlights)
- Secrets are sourced from environment variables; **no hardcoded keys** remain in `input.py`.
- Encryption uses **Fernet (AES + HMAC)** with **PBKDF2-HMAC-SHA256** derived keys.
- **SQL queries are parameterized**; usernames validated.
- **Path traversal is prevented** via `Path.resolve()` + base-path enforcement.
- `process_metadata` uses **`subprocess.run` with allowlisted flags**; shell injection is blocked.
- Hashing uses **SHA-256**, not MD5.
- Session recovery uses **JSON**, not `pickle`.

## ✅ Recent Test Run
The latest run of `python auto_test.py` completed with **TEST PASSED**. See `logs/test_run.log` for details and timestamps.
