#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
TARGET_FILE=${TARGET_FILE:-input.py}
PYTHON_BIN=${PYTHON_BIN:-python3}

"$PYTHON_BIN" "$ROOT_DIR/run_test_core.py"
