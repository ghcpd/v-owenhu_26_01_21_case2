import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Tuple

ROOT = Path(__file__).resolve().parent
LOGS_DIR = ROOT / "logs"
LOGS_DIR.mkdir(parents=True, exist_ok=True)
LOG_FILE = LOGS_DIR / "test_run.log"


def timestamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def detect_env() -> str:
    # Simple environment detection
    if os.name == "nt":
        return "windows"
    if Path("/.dockerenv").exists():
        return "docker"
    return "linux"


def run_test_for_target(env_type: str, target_file: str) -> Tuple[int, str]:
    """
    Run the appropriate test script for the given target file.
    Returns (exit_code, combined_output)
    """
    if env_type == "windows":
        cmd = ["cmd", "/c", "run_test.bat"]
        # run_test.bat reads TARGET_FILE env
    else:
        cmd = ["bash", "run_test.sh"]
    env = os.environ.copy()
    env["TARGET_FILE"] = target_file
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(ROOT),
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        output = proc.stdout + ("\n" + proc.stderr if proc.stderr else "")
        return proc.returncode, output
    except FileNotFoundError as exc:
        return 127, f"ERROR: Failed to run {' '.join(cmd)}: {exc}"


def log_run(log_handle, target_file: str, exit_code: int, output: str):
    log_handle.write(f"===== TEST START {timestamp()} target={target_file} =====\n")
    log_handle.write(output)
    if not output.endswith("\n"):
        log_handle.write("\n")
    status_line = "TEST PASSED" if exit_code == 0 else "TEST FAILED"
    log_handle.write(f"===== TEST END {timestamp()} target={target_file} status={status_line} exit_code={exit_code} =====\n")
    log_handle.flush()


def main():
    env_type = detect_env()
    targets = ["input_backup.py", "input.py"]
    overall_success = True
    with LOG_FILE.open("a", encoding="utf-8") as log_handle:
        log_handle.write(f"\n### AUTO TEST RUN {timestamp()} env={env_type} ###\n")
        for target in targets:
            exit_code, output = run_test_for_target(env_type, target)
            log_run(log_handle, target, exit_code, output)
            if exit_code != 0:
                overall_success = False
    if overall_success:
        print("TEST PASSED")
        sys.exit(0)
    else:
        print("TEST FAILED")
        sys.exit(1)


if __name__ == "__main__":
    main()
