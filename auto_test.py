import datetime
import os
import pathlib
import platform
import subprocess
from typing import List, Tuple

WORKSPACE = pathlib.Path(__file__).parent.resolve()
LOG_DIR = WORKSPACE / "logs"
LOG_FILE = LOG_DIR / "test_run.log"
LOG_DIR.mkdir(exist_ok=True)

def log_line(message: str) -> None:
    timestamp = datetime.datetime.now(datetime.UTC).isoformat()
    with LOG_FILE.open("a", encoding="utf-8") as log_f:
        log_f.write(f"[{timestamp}] {message}\n")


def detect_environment() -> str:
    if pathlib.Path("/.dockerenv").exists():
        return "Docker"
    system = platform.system()
    if system == "Windows":
        return "Windows"
    return "Linux/macOS"


def build_command(target: str) -> List[str]:
    system = platform.system()
    if system == "Windows":
        return ["cmd", "/c", "run_test.bat", target]
    return ["bash", "run_test.sh", target]


def run_single(target: str) -> Tuple[bool, str]:
    cmd = build_command(target)
    log_line(f"Starting tests for {target} with command: {' '.join(cmd)}")
    result = subprocess.run(cmd, cwd=WORKSPACE, capture_output=True, text=True)
    combined_output = (result.stdout or "") + (result.stderr or "")
    log_line(f"Output for {target}:\n{combined_output.strip()}")
    status = result.returncode == 0
    log_line(f"Completed tests for {target} with status: {'PASS' if status else 'FAIL'}")
    return status, combined_output


def main() -> None:
    env = detect_environment()
    log_line(f"Detected environment: {env}")
    targets = ["input_backup.py", "input.py"]
    all_passed = True
    for target in targets:
        passed, _ = run_single(target)
        if not passed:
            all_passed = False
    final_status = "TEST PASSED" if all_passed else "TEST FAILED"
    log_line(final_status)
    print(final_status)
    if not all_passed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
