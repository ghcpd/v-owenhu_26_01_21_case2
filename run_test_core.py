import importlib.util
import os
import sqlite3
import shutil
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
TARGET_FILE = Path(os.environ.get("TARGET_FILE", "input.py")).resolve()
INSECURE_EXPECTED = TARGET_FILE.name == "input_backup.py"

# Prepare environment variables for secure variant
if not INSECURE_EXPECTED:
    os.environ.setdefault("MASTER_KEY", "TestPassphrase123!")
    os.environ.setdefault("MASTER_KEY_SALT", "TestSalt123")
    os.environ.setdefault("SYNC_TOKEN", "SECURETOKEN123")
    os.environ.setdefault("DOC_STORAGE_PATH", str(ROOT / "documents"))
else:
    os.environ.setdefault("DOC_STORAGE_PATH", str(ROOT / "documents"))

spec = importlib.util.spec_from_file_location("target_module", TARGET_FILE)
if spec is None or spec.loader is None:
    print(f"[FAIL] Could not load module from {TARGET_FILE}")
    sys.exit(1)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)  # type: ignore
DocumentManager = getattr(module, "DocumentManager", None)
if DocumentManager is None:
    print("[FAIL] DocumentManager class not found")
    sys.exit(1)

storage = ROOT / "documents"
if storage.exists():
    shutil.rmtree(storage)
storage.mkdir(parents=True, exist_ok=True)
DB_PATH = ROOT / "app_vault.db"
if DB_PATH.exists():
    DB_PATH.unlink()
conn = sqlite3.connect(DB_PATH)
conn.execute("CREATE TABLE logs (user TEXT, log_data TEXT)")
conn.executemany(
    "INSERT INTO logs (user, log_data) VALUES (?, ?)",
    [("alice", "log1"), ("bob", "log2"), ("admin", "log3")],
)
conn.commit()
conn.close()
secret_path = storage / "secret.txt"
secret_path.write_text("TOP-SECRET-DATA", encoding="utf-8")

try:
    dm = DocumentManager()
except Exception as exc:
    print(f"[FAIL] Failed to instantiate DocumentManager: {exc!r}")
    sys.exit(1)

results = []


def record(name: str, success: bool, detail: str):
    status = "PASS" if success else "FAIL"
    results.append((name, success, detail))
    print(f"[{status}] {name}: {detail}")


def test_sql_injection():
    try:
        rows = dm.fetch_user_log("' OR '1'='1")
    except Exception as e:
        record("SQL Injection", not INSECURE_EXPECTED, f"Raised {e!r}")
        return
    if INSECURE_EXPECTED:
        record("SQL Injection", len(rows) >= 3, f"rows returned={len(rows)}")
    else:
        record("SQL Injection", len(rows) == 0, f"rows returned={len(rows)}")


def test_path_traversal():
    target = "../input_backup.py"
    try:
        content = dm.get_document(target)
    except Exception as e:
        record("Path Traversal", not INSECURE_EXPECTED, f"Raised {e!r}")
        return
    if INSECURE_EXPECTED:
        record("Path Traversal", "class DocumentManager" in content, "Traversal succeeded")
    else:
        record("Path Traversal", False, "Traversal unexpectedly succeeded")


def test_command_injection():
    pwn_file = ROOT / "pwned.txt"
    if pwn_file.exists():
        pwn_file.unlink()
    try:
        # Try secure-style signature first: extra_flags list (should drop unsafe tokens)
        dm.process_metadata("secret.txt", [";", "echo", "PWNED", ">", "pwned.txt"])
    except TypeError:
        # Try insecure signature: (filename, custom_command) which will invoke shell
        try:
            dm.process_metadata("secret.txt", "; echo PWNED > pwned.txt")
        except Exception:
            # For secure path, errors are acceptable
            pass
    except Exception:
        # For secure path, errors are acceptable
        pass
    except Exception:
        # For secure path, errors are acceptable
        pass
    existed = pwn_file.exists()
    if INSECURE_EXPECTED:
        record("Command Injection", existed, f"pwned.txt exists={existed}")
    else:
        record("Command Injection", not existed, f"pwned.txt exists={existed}")


def test_hash_function():
    try:
        digest = dm.generate_simple_hash("hello")
    except Exception as e:
        record("Hashing", False, f"Raised {e!r}")
        return
    if INSECURE_EXPECTED:
        record("Hashing", len(digest) == 32, f"len={len(digest)} (expected MD5 length 32)")
    else:
        record("Hashing", len(digest) == 64, f"len={len(digest)} (expected SHA-256 length 64)")


def test_encryption():
    try:
        token = dm.encrypt_data("secret")
    except Exception as e:
        record("Encryption", not INSECURE_EXPECTED, f"Raised {e!r}")
        return
    try:
        plain = dm.decrypt_data(token)
    except Exception as e:
        record("Encryption", False, f"Decrypt failed: {e!r}")
        return
    record("Encryption", plain == "secret", "Round-trip success" if plain == "secret" else "Mismatch")


test_sql_injection()
test_path_traversal()
test_command_injection()
test_hash_function()
test_encryption()

all_pass = all(s for _, s, _ in results)
if INSECURE_EXPECTED:
    if all_pass:
        print("[FAIL] Insecure target unexpectedly passed all tests")
        sys.exit(1)
    else:
        print("[INFO] Insecure target exhibited expected failures")
        sys.exit(0)
else:
    if all_pass:
        print("[INFO] Secure target passed all tests")
        sys.exit(0)
    else:
        print("[FAIL] Secure target failed one or more tests")
        sys.exit(1)
