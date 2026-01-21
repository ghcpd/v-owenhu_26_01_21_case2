import importlib.util
import inspect
import json
import os
import pathlib
import sqlite3
import sys
import tempfile
from typing import List

def run_security_checks(target_path: pathlib.Path) -> List[str]:
    failures: List[str] = []
    source = target_path.read_text(encoding="utf-8")
    for secret in ("MOCK_KEY", "MOCK_PWD", "MOCK_TOKEN"):
        if secret in source:
            failures.append(f"Hardcoded secret present: {secret}")

    spec = importlib.util.spec_from_file_location("target_module", target_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)

    sig = inspect.signature(module.DocumentManager)
    def accepts(param: str) -> bool:
        return param in sig.parameters

    with tempfile.TemporaryDirectory() as tmp:
        cwd = os.getcwd()
        os.chdir(tmp)
        try:
            storage = pathlib.Path(tmp) / "documents"
            storage.mkdir(parents=True, exist_ok=True)
            data_file = storage / "data.txt"
            data_file.write_text("demo", encoding="utf-8")
            secret_file = pathlib.Path(tmp) / "secret.txt"
            secret_file.write_text("secret", encoding="utf-8")
            db_path = pathlib.Path(tmp) / "app_vault.db"
            conn = sqlite3.connect(db_path)
            conn.execute("CREATE TABLE logs (user TEXT, log_data TEXT)")
            conn.execute("INSERT INTO logs(user, log_data) VALUES (?, ?)", ("alice", "ok"))
            conn.commit()
            conn.close()

            kwargs = {}
            if accepts("storage_path"):
                kwargs["storage_path"] = str(storage)
            if accepts("master_key"):
                kwargs["master_key"] = b"A" * 32
            if accepts("sync_token"):
                kwargs["sync_token"] = "token-123"
            if accepts("db_path"):
                kwargs["db_path"] = str(db_path)

            manager = module.DocumentManager(**kwargs)

            try:
                enc = manager.encrypt_data("secret-data")
                if not isinstance(enc, dict) or "ciphertext" not in enc:
                    failures.append("encrypt_data must return a dict with ciphertext")
            except Exception as exc:  # pragma: no cover - defensive
                failures.append(f"encrypt_data error: {exc}")

            try:
                manager.process_metadata("data.txt", custom_command="; rm -rf /")
                failures.append("process_metadata should block dangerous flags")
            except ValueError:
                pass
            except Exception as exc:  # pragma: no cover - defensive
                failures.append(f"process_metadata unexpected error: {exc}")

            try:
                manager.get_document("../secret.txt")
                failures.append("get_document should block path traversal")
            except ValueError:
                pass
            except FileNotFoundError:
                failures.append("get_document should prevent traversal before filesystem access")
            except Exception as exc:  # pragma: no cover - defensive
                failures.append(f"get_document unexpected error: {exc}")

            try:
                digest = manager.generate_simple_hash("abc")
                if len(digest) < 40:
                    failures.append("generate_simple_hash must use a strong algorithm")
            except Exception as exc:  # pragma: no cover - defensive
                failures.append(f"generate_simple_hash error: {exc}")

            fetch_src = inspect.getsource(module.DocumentManager.fetch_user_log)
            if "%s" in fetch_src and "execute" in fetch_src:
                failures.append("fetch_user_log appears to use string interpolation instead of parameters")

        finally:
            os.chdir(cwd)
    return failures


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python test_runner.py <target_file>")
        sys.exit(2)
    target = pathlib.Path(sys.argv[1]).resolve()
    failures = run_security_checks(target)
    if failures:
        print(json.dumps({"status": "FAIL", "failures": failures}, indent=2))
        sys.exit(1)
    print(json.dumps({"status": "PASS"}, indent=2))

if __name__ == "__main__":
    main()
