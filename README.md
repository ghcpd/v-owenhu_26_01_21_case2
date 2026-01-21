# Security Hardening Artifacts

## Overview
- input.py: hardened DocumentManager implementation.
- input_backup.py: original vulnerable snapshot.
- report.json: structured vulnerability and fix details.
- requirements.txt: Python dependencies (cryptography).
- setup.sh: create and install a local venv (Linux/macOS).
- run_test.sh / run_test.bat: run deterministic security checks against a target file.
- test_runner.py: shared Python test harness used by the platform scripts.
- auto_test.py: detects platform, runs tests on input_backup.py then input.py, and logs results.
- Dockerfile: container recipe to run auto_test.py in isolation.
- logs/test_run.log: aggregated test outputs with timestamps.

## Environment setup (Linux/macOS)
1. `bash setup.sh`
2. `source .venv/bin/activate`
3. `pip install -r requirements.txt` (already done by setup.sh)

## Environment setup (Windows)
1. `python -m venv .venv`
2. `.\.venv\Scripts\activate`
3. `pip install -r requirements.txt`

## Running tests directly
- Linux/macOS: `bash run_test.sh input.py`
- Windows: `run_test.bat input.py`
- Swap `input.py` with `input_backup.py` to see the failing baseline.

## Automatic test runner
- Run `python auto_test.py` (or use the Dockerfile build/run flow) to auto-detect the platform and execute tests for both input_backup.py and input.py in sequence.
- auto_test.py writes detailed output to logs/test_run.log and prints a final status line of either `TEST PASSED` or `TEST FAILED`.

## Logs
- Review `logs/test_run.log` for timestamped runs, per-file status, and the final TEST PASSED/TEST FAILED marker.
